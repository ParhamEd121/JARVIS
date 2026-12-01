import asyncio
import json
import os
import threading
from pathlib import Path

from router import Router
from stt import STT
from tts import TTS
from input_controller import InputController
from llm import LLM
from ui_manager import UIManager
from ui_launcher import UILauncher
from web_bridge.signals import (
    OPERATION_STARTED,
    OPERATION_FINISHED,
    MEMORY_LOADED,
    MEMORY_SAVED,
    MEMORY_ERROR,
)


def main():
    print("=== JARVIS V5 ===")

    try:
        controller = InputController()
        tts = TTS(controller)
        stt = STT(controller)
        router = Router()
    except Exception as error:
        print(f"[MAIN] Startup Error: {error}")
        return

    ui = UIManager()
    launcher = UILauncher()

    operation_lock = threading.RLock()
    active_operation = {"cancel_event": None, "kind": None}

    # The UI edits the same long-term memory file used by the project.
    memory_file = Path(__file__).resolve().parent / "data" / "memory.json"
    memory_lock = threading.Lock()

    def load_memory_file():
        with memory_lock:
            if not memory_file.exists():
                raise FileNotFoundError(
                    f"Memory file not found: {memory_file}"
                )
            with memory_file.open("r", encoding="utf-8") as file:
                items = json.load(file)

        if not isinstance(items, list) or not all(
            isinstance(item, str) for item in items
        ):
            raise ValueError("memory.json must contain a JSON array of strings.")
        return items

    def save_memory_file(items):
        if not isinstance(items, list) or not all(
            isinstance(item, str) for item in items
        ):
            raise ValueError("Memory must be a list of text items.")

        # Remove whitespace-only rows, while preserving the user's text.
        clean_items = [item for item in items if item.strip()]
        memory_file.parent.mkdir(parents=True, exist_ok=True)
        temp_file = memory_file.with_name(memory_file.name + ".tmp")

        with memory_lock:
            try:
                with temp_file.open("w", encoding="utf-8", newline="\n") as file:
                    json.dump(clean_items, file, ensure_ascii=False, indent=4)
                    file.write("\n")
                os.replace(temp_file, memory_file)
            finally:
                if temp_file.exists():
                    temp_file.unlink()

        return clean_items

    def begin_operation(kind):
        with operation_lock:
            if active_operation["cancel_event"] is not None:
                return None

            cancel_event = threading.Event()
            active_operation["cancel_event"] = cancel_event
            active_operation["kind"] = kind
            LLM.begin_operation()

        ui.send_event(OPERATION_STARTED, {"kind": kind})
        return cancel_event

    def finish_operation(cancel_event):
        with operation_lock:
            if active_operation["cancel_event"] is not cancel_event:
                return
            kind = active_operation["kind"]
            active_operation["cancel_event"] = None
            active_operation["kind"] = None

        if kind == "voice":
            ui.stop_listening()
        ui.stop_speaking()
        if ui.core.state != "ERROR":
            ui.set_state("READY")
        ui.send_event(OPERATION_FINISHED, {"kind": kind})

    def stop_active_operation():
        with operation_lock:
            cancel_event = active_operation["cancel_event"]
            kind = active_operation["kind"]
            if cancel_event is None or cancel_event.is_set():
                return
            cancel_event.set()

        print(f"[MAIN] Stop requested for {kind or 'operation'}")
        # Cancel recording, active Ollama generation, Piper synthesis, and audio.
        stt.cancel()
        LLM.cancel_current()
        tts.stop()
        if kind == "voice":
            ui.stop_listening()
        ui.stop_speaking()
        ui.set_state("READY")

    def handle_ui_command(command):
        event = command.get("command")
        data = command.get("data")
        print(f"[MAIN] Command received: {event}")

        if event == "STOP":
            stop_active_operation()
            return

        if event == "EXIT":
            print("[MAIN] Exit requested from UI")
            stop_active_operation()
            launcher.close_window()
            return

        if event == "LOAD_MEMORY":
            try:
                items = load_memory_file()
                ui.send_event(MEMORY_LOADED, {"items": items})
            except Exception as error:
                print(f"[MAIN] Memory load error: {error}")
                ui.send_event(MEMORY_ERROR, {"message": str(error)})
            return

        if event == "SAVE_MEMORY":
            try:
                if not isinstance(data, dict):
                    raise ValueError("Invalid memory save request.")
                items = save_memory_file(data.get("items"))
                ui.send_event(MEMORY_SAVED, {"count": len(items)})
            except Exception as error:
                print(f"[MAIN] Memory save error: {error}")
                ui.send_event(MEMORY_ERROR, {"message": str(error)})
            return

        if event == "USER_MESSAGE":
            if not isinstance(data, dict):
                return
            message = data.get("message", "")
            if not isinstance(message, str):
                return
            message = message.strip()
            if not message:
                return

            cancel_event = begin_operation("text")
            if cancel_event is None:
                print("[MAIN] An operation is already active; ignoring new message.")
                return

            try:
                print(f"[USER] {message}")
                ui.set_state("THINKING")
                reply = router.handle(message)

                if cancel_event.is_set() or LLM.is_cancelled():
                    return

                print(f"[JARVIS] {reply}")
                ui.send_message(reply)

                if cancel_event.is_set():
                    return

                ui.set_state("SPEAKING")
                ui.start_speaking()
                tts.speak(str(reply), cancel_event=cancel_event)

            except Exception as error:
                print(f"[MAIN] Message error: {error}")
                if not cancel_event.is_set():
                    ui.set_state("ERROR")
            finally:
                finish_operation(cancel_event)
            return

        if event == "VOICE_START":
            cancel_event = begin_operation("voice")
            if cancel_event is None:
                print("[MAIN] An operation is already active; ignoring voice start.")
                return

            ui.set_state("LISTENING")
            ui.start_listening()

            def voice_loop(operation_cancel_event):
                try:
                    if operation_cancel_event.is_set():
                        return

                    print("[MAIN] Listening...")
                    user_input = stt.listen(cancel_event=operation_cancel_event)

                    if operation_cancel_event.is_set() or not user_input:
                        return

                    user_input = user_input.strip()
                    if not user_input:
                        return

                    print(f"[USER] {user_input}")
                    ui.send_user_transcription(user_input)

                    if operation_cancel_event.is_set():
                        return

                    ui.set_state("THINKING")
                    reply = router.handle(user_input)

                    if operation_cancel_event.is_set() or LLM.is_cancelled():
                        return

                    print(f"[JARVIS] {reply}")
                    ui.send_message(reply)

                    if operation_cancel_event.is_set():
                        return

                    ui.set_state("SPEAKING")
                    ui.start_speaking()
                    tts.speak(str(reply), cancel_event=cancel_event)

                except Exception as error:
                    print(f"[MAIN] Voice error: {error}")
                    if not operation_cancel_event.is_set():
                        ui.set_state("ERROR")
                finally:
                    finish_operation(operation_cancel_event)

            threading.Thread(
                target=voice_loop,
                args=(cancel_event,),
                daemon=True,
                name="JarvisVoiceOperation",
            ).start()
            return

        if event == "VOICE_STOP":
            with operation_lock:
                is_voice_operation = active_operation["kind"] == "voice"
                cancel_event = active_operation["cancel_event"]

            # VOICE_STOP means finish recording and transcribe. The unified
            # STOP command cancels the whole operation and discards audio.
            if is_voice_operation and cancel_event is not None and not cancel_event.is_set():
                print("[MAIN] Voice recording stop requested")
                stt.stop()
            return

        if event == "OPEN_MEMORY":
            print("[MAIN] OPEN_MEMORY received")
        elif event == "OPEN_PLUGINS":
            print("[MAIN] OPEN_PLUGINS received")
        else:
            print(f"[MAIN] Unknown command: {event}")

    ui.set_command_callback(handle_ui_command)

    def run_ui_manager():
        async def ui_loop():
            await ui.start()
            try:
                while ui.running:
                    await asyncio.sleep(0.25)
            except asyncio.CancelledError:
                pass
            finally:
                await ui.stop()

        asyncio.run(ui_loop())

    ui_manager_thread = threading.Thread(
        target=run_ui_manager,
        daemon=True,
        name="JarvisUIManager",
    )
    ui_manager_thread.start()

    try:
        launcher.run()
    except KeyboardInterrupt:
        print("\n[MAIN] Shutdown requested")
    except Exception as error:
        print(f"[MAIN] UI error: {error}")
    finally:
        stop_active_operation()
        print("[MAIN] Stopping UI Manager...")
        try:
            ui_loop = ui._loop
            if ui_loop and ui_loop.is_running():
                shutdown_future = asyncio.run_coroutine_threadsafe(
                    ui.stop(),
                    ui_loop,
                )
                shutdown_future.result(timeout=10)

            if ui_manager_thread.is_alive():
                ui_manager_thread.join(timeout=5)
        except Exception as error:
            print(f"[MAIN] UI shutdown error: {error}")

        print("[MAIN] JARVIS stopped.")


if __name__ == "__main__":
    from starter import start_ollama
    start_ollama()
    main()
