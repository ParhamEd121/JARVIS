import threading
import time

import numpy as np
import sounddevice as sd
from faster_whisper import WhisperModel

from config import (
    WHISPER_MODEL,
    SAMPLE_RATE,
)


class STT:

    def __init__(
        self,
        controller=None
    ):

        self.controller = controller

        self.model = WhisperModel(
            WHISPER_MODEL,
            device="cpu",
            compute_type="int8"
        )

        self._stop_event = threading.Event()

        self._cancel_event = threading.Event()

        self._active = False

        self._stream = None

        self._audio = []

        self._lock = threading.Lock()

    # =========================================
    # LISTEN
    # =========================================

    def listen(self, cancel_event=None) -> str:

        with self._lock:

            if self._active:

                print(
                    "[STT] Already listening."
                )

                return ""

            self._active = True

            self._audio = []

            self._stop_event.clear()
            self._cancel_event.clear()

        print(
            "[STT] Recording started..."
        )

        def callback(
            indata,
            frames,
            time_info,
            status
        ):

            if status:

                print(
                    f"[STT] {status}"
                )

            with self._lock:

                if self._active:

                    self._audio.append(
                        indata.copy()
                    )

        try:

            self._stream = sd.InputStream(
                samplerate=SAMPLE_RATE,
                channels=1,
                callback=callback
            )

            self._stream.start()

            while not self._stop_event.is_set():

                if cancel_event is not None and cancel_event.is_set():
                    self._cancel_event.set()
                    self._stop_event.set()
                    break

                time.sleep(
                    0.05
                )

            self._stream.stop()
            self._stream.close()

            self._stream = None

            with self._lock:

                audio_chunks = list(
                    self._audio
                )

                self._audio = []

                self._active = False

            if self._cancel_event.is_set() or (cancel_event is not None and cancel_event.is_set()):

                print("[STT] Recording cancelled.")
                return ""

            if not audio_chunks:

                print(
                    "[STT] No audio captured."
                )

                return ""

            audio = np.concatenate(
                audio_chunks,
                axis=0
            ).flatten()

            print(
                "[STT] Transcribing..."
            )

            segments, _ = (
                self.model.transcribe(
                    audio,
                    language=None
                )
            )

            text = "".join(
                segment.text
                for segment in segments
            )

            text = text.strip()

            print(
                f"[STT] Transcription: {text}"
            )

            return text

        except Exception as error:

            print(
                f"[STT] Error: {error}"
            )

            return ""

        finally:

            if self._stream is not None:

                try:

                    self._stream.stop()

                except Exception:
                    pass

                try:

                    self._stream.close()

                except Exception:
                    pass

                self._stream = None

            with self._lock:

                self._active = False

                self._audio = []

            self._stop_event.clear()
            self._cancel_event.clear()

            print(
                "[STT] Listening session ended."
            )

    # =========================================
    # STOP
    # =========================================

    def stop(self):

        if not self._active:

            return

        print(
            "[STT] Stop requested."
        )

        self._stop_event.set()

    def cancel(self):
        """Cancel recording and discard captured audio without transcribing."""
        print("[STT] Recording cancellation requested.")
        self._cancel_event.set()
        self._stop_event.set()

    # =========================================
    # STATUS
    # =========================================

    @property
    def active(self):

        return self._active