import os
import re
import subprocess
import tempfile
import threading
import time

import sounddevice as sd
import soundfile as sf

from config import PIPER_EXE, PIPER_MODELS


class TTS:
    def __init__(self, controller):
        self.controller = controller
        self._stop_event = threading.Event()
        self._process = None
        self._lock = threading.RLock()

    def detect_language(self, text: str) -> str:
        persian = len(re.findall(r"[\u0600-\u06FF]", text))
        english = len(re.findall(r"[A-Za-z]", text))
        return "fa" if persian >= english else "en"

    def stop(self):
        """Stop both Piper synthesis and audio playback, if active."""
        self._stop_event.set()

        with self._lock:
            process = self._process

        if process is not None and process.poll() is None:
            try:
                process.terminate()
                try:
                    process.wait(timeout=0.5)
                except subprocess.TimeoutExpired:
                    process.kill()
                    process.wait(timeout=0.5)
            except Exception as error:
                print(f"[TTS] Could not stop Piper process: {error}")

        try:
            sd.stop()
        except Exception:
            pass

    def _is_cancelled(self, cancel_event=None):
        return self._stop_event.is_set() or (cancel_event is not None and cancel_event.is_set())

    def play_audio(self, wav_path: str, cancel_event=None):
        if self._is_cancelled(cancel_event):
            return

        data, sample_rate = sf.read(wav_path, dtype="float32")
        if self._is_cancelled(cancel_event):
            return

        sd.play(data, sample_rate)
        try:
            while not self._is_cancelled(cancel_event):
                try:
                    stream = sd.get_stream()
                    if stream is None or not stream.active:
                        break
                except Exception:
                    break

                if self.controller and self.controller.is_cancelled():
                    self.stop()
                    break

                time.sleep(0.05)
        finally:
            if self._is_cancelled(cancel_event):
                try:
                    sd.stop()
                except Exception:
                    pass
            if self.controller and self.controller.is_cancelled():
                self.controller.reset()

    def preprocess_text(self, text: str) -> str:
        text = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
        text = re.sub(r"`[^`]*`", "", text)
        text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
        text = re.sub(r"https?://\S+", "", text)
        text = re.sub(r"\S+@\S+", "", text)
        text = re.sub(r"^#+\s*", "", text, flags=re.MULTILINE)
        text = re.sub(r"^\|.*\|$", "", text, flags=re.MULTILINE)
        text = re.sub(r"[*_~]", "", text)
        text = re.sub(r"[\\/@#$%^&+=<>|]", " ", text)
        text = re.sub(r"\s+", " ", text)
        return text.strip()

    def speak(self, text: str, cancel_event=None):
        # Each new speak call starts a fresh TTS session. The main operation's
        # cancellation event is checked before calling speak().
        self._stop_event.clear()
        text = self.preprocess_text(str(text))
        if not text or self._is_cancelled(cancel_event):
            return

        language = self.detect_language(text)
        voice = PIPER_MODELS[language]

        fd, output_file = tempfile.mkstemp(suffix=".wav")
        os.close(fd)
        process = None

        try:
            process = subprocess.Popen(
                [
                    PIPER_EXE,
                    "--model", voice["model"],
                    "--output_file", output_file,
                    "--length_scale", str(voice["length_scale"]),
                ],
                stdin=subprocess.PIPE,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )

            with self._lock:
                self._process = process
                should_stop = self._is_cancelled(cancel_event)

            if should_stop:
                self.stop()
                return

            try:
                process.stdin.write(text.encode("utf-8"))
                process.stdin.close()
            except (BrokenPipeError, OSError):
                if self._is_cancelled(cancel_event):
                    return
                raise

            while process.poll() is None:
                if self._is_cancelled(cancel_event):
                    self.stop()
                    return
                time.sleep(0.05)

            if process.returncode != 0:
                if self._is_cancelled(cancel_event):
                    return
                raise subprocess.CalledProcessError(process.returncode, process.args)

            if not self._is_cancelled(cancel_event):
                self.play_audio(output_file, cancel_event=cancel_event)

        finally:
            with self._lock:
                if self._process is process:
                    self._process = None
            if process is not None and process.poll() is None:
                try:
                    process.terminate()
                except Exception:
                    pass
            if os.path.exists(output_file):
                try:
                    os.remove(output_file)
                except OSError:
                    pass
