from dataclasses import dataclass
from typing import Any, Callable


@dataclass
class UIEvent:
    event: str
    data: Any = None


class EventBus:

    def __init__(self):
        self._listeners: dict[str, list[Callable]] = {}

    def subscribe(
        self,
        event: str,
        callback: Callable
    ):
        if event not in self._listeners:
            self._listeners[event] = []

        self._listeners[event].append(callback)

        def unsubscribe():
            listeners = self._listeners.get(event, [])

            if callback in listeners:
                listeners.remove(callback)

        return unsubscribe

    def emit(
        self,
        event: str,
        data: Any = None
    ):
        listeners = self._listeners.get(event, [])

        ui_event = UIEvent(
            event=event,
            data=data
        )

        for callback in listeners:
            try:
                callback(ui_event)

            except Exception as error:
                print(
                    f"[EventBus] "
                    f"Error handling '{event}': {error}"
                )

    def clear(self):
        self._listeners.clear()