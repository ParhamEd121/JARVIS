import threading
from typing import Iterator

from ollama import Client
from config import MODEL_NAME, OLLAMA_HOST


class LLM:
    """Ollama wrapper that preserves chat()'s string return contract."""

    # All LLM instances used by one JARVIS operation share cancellation.
    # This lets Stop interrupt Router, Planner, and Rewriter generations.
    _cancel_event = threading.Event()

    def __init__(self):
        self.client = Client(host=OLLAMA_HOST)

    @classmethod
    def begin_operation(cls):
        """Clear cancellation before starting a new top-level operation."""
        cls._cancel_event.clear()

    @classmethod
    def cancel_current(cls):
        """Request cancellation of any active streamed Ollama response."""
        cls._cancel_event.set()

    @classmethod
    def is_cancelled(cls) -> bool:
        return cls._cancel_event.is_set()

    def chat(self, messages: list) -> str:
        """Return the complete response as a string, for old call sites."""
        return "".join(self.stream_chat(messages))

    def stream_chat(self, messages: list) -> Iterator[str]:
        """Yield response text chunks as Ollama generates them."""
        response_stream = self.client.chat(
            model=MODEL_NAME,
            messages=messages,
            stream=True,
        )

        try:
            for chunk in response_stream:
                if self._cancel_event.is_set():
                    break

                content = chunk.get("message", {}).get("content", "")
                if content:
                    yield content

                if chunk.get("done", False):
                    break

                if self._cancel_event.is_set():
                    break
        finally:
            # Closing the iterator helps the client release its HTTP stream.
            close = getattr(response_stream, "close", None)
            if callable(close):
                close()
