import subprocess
import sys
import time

import requests

from config import OLLAMA_HOST


def is_ollama_running() -> bool:
    """Check if Ollama server is already running."""
    try:
        response = requests.get(f"{OLLAMA_HOST}/api/tags", timeout=1)
        return response.status_code == 200
    except requests.RequestException:
        return False


def start_ollama() -> None:
    """Start Ollama server if it is not already running."""

    if is_ollama_running():
        return

    creationflags = 0
    if sys.platform == "win32":
        creationflags = subprocess.CREATE_NO_WINDOW

    subprocess.Popen(
        ["ollama", "serve"],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=creationflags,
    )

    for _ in range(15):
        if is_ollama_running():
            return
        time.sleep(1)

    raise RuntimeError("Failed to start Ollama server.")