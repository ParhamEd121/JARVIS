import os

# ------------- LLM -----------------
MODEL_NAME = "gpt-oss:20b"
OLLAMA_HOST = "http://localhost:11434"

# ------------- STT -----------------
WHISPER_MODEL = "models/faster-whisper-small"
SAMPLE_RATE = 16000

# ------------- TTS -----------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

PIPER_DIR = os.path.join(BASE_DIR, "models", "piper")
PIPER_EXE = os.path.join(PIPER_DIR, "piper.exe")

PIPER_MODELS = {
    "fa": {
        "model": os.path.join(PIPER_DIR, "fa", "fa_IR-amir-medium.onnx"),
        "length_scale": 1.4,
    },
    "en": {
        "model": os.path.join(PIPER_DIR, "en", "en_US-bryce-medium.onnx"),
        "length_scale": 0.85,
    },
}