from .events import EventBus
from .signals import USER_MESSAGE


class ChatBridge:

    def __init__(self, events: EventBus):
        self.events = events

    def user_message(self, message: str):

        if not message:
            return

        self.events.emit(
            USER_MESSAGE,
            {
                "message": message
            }
        )