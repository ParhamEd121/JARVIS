JARVIS Release 1 - Unified Stop Patch

This patch modifies only the files listed below. Back up the original files before replacing them.

Copy to these exact destinations in the project:
- main.py -> project root/main.py
- llm.py -> project root/llm.py
- stt.py -> project root/stt.py
- tts.py -> project root/tts.py
- ui_manager.py -> project root/ui_manager.py
- command_handler.py -> project root/command_handler.py
- web_bridge/signals.py -> project root/web_bridge/signals.py
- frontend/src/components/Chat/Chat.jsx -> project root/frontend/src/components/Chat/Chat.jsx

What this patch changes:
- Keeps LLM.chat(messages) returning a string, while consuming Ollama's stream internally so generation can be cancelled.
- Adds a STOP UI command and operation lifecycle signals.
- Runs synchronous UI command handling in a worker thread so the WebSocket event loop can receive STOP while work is running.
- Allows STT stop to finish recording and transcribe; unified STOP cancels and discards captured audio.
- Allows TTS synthesis (Piper subprocess) and playback to be stopped.
- Changes the Chat send button to a square Stop control while an operation is active.

Important limitations:
- A running external tool action is not forcibly terminated by this patch. The result will be discarded if the operation has been cancelled, but a tool already executing may finish in the background.
- This patch does not implement streaming text display in the React chat. That remains a separate follow-up task.
- This patch does not add the application exit control yet.

Suggested manual tests:
1. Send a long text prompt and press the square Stop control during generation.
2. Start Voice, then press the microphone button to end recording and transcribe.
3. Start Voice, then press the square Stop control while recording; verify the recording is discarded.
4. While TTS is synthesizing or speaking, press Stop; verify Piper/audio stops.
5. After each stop, verify the UI returns to an idle state and another request can be started.
6. Verify ordinary Chat, Voice, and Tool/Planner paths still work.

Python syntax checks passed for the modified Python files. Full runtime tests require the project's normal environment and dependencies.
