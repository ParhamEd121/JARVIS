from .events import EventBus
from .signals import (
    OPEN_MEMORY,
    OPEN_PLUGINS,
)


class QuickAccess:

    def __init__(self, events: EventBus):

        self.events = events


    def open_memory(self):

        self.events.emit(
            OPEN_MEMORY
        )


    def open_plugins(self):

        self.events.emit(
            OPEN_PLUGINS
        )
