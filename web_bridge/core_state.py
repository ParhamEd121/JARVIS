from .events import EventBus
from .signals import STATE_CHANGED


class CoreState:

    VALID_STATES = {
        "READY",
        "LISTENING",
        "THINKING",
        "PROCESSING",
        "SPEAKING",
        "ERROR",
    }

    def __init__(self, events: EventBus):
        self.events = events
        self._state = "READY"

    @property
    def state(self):
        return self._state

    def set_state(self, state: str):

        state = state.upper()

        if state not in self.VALID_STATES:
            raise ValueError(
                f"Invalid Jarvis state: {state}"
            )

        if state == self._state:
            return

        previous = self._state

        self._state = state

        self.events.emit(
            STATE_CHANGED,
            {
                "state": state,
                "previous": previous,
            }
        )

    def ready(self):
        self.set_state("READY")

    def listening(self):
        self.set_state("LISTENING")

    def thinking(self):
        self.set_state("THINKING")

    def processing(self):
        self.set_state("PROCESSING")

    def speaking(self):
        self.set_state("SPEAKING")

    def error(self):
        self.set_state("ERROR")