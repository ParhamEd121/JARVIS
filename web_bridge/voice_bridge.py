from .events import EventBus
from .signals import (
    SPEAKING_STARTED,
    SPEAKING_STOPPED,
    VOICE_STARTED,
    VOICE_STOPPED,
)


class VoiceBridge:

    def __init__(self, events: EventBus):

        self.events = events

        self._listening = False
        self._speaking = False


    @property
    def listening(self):
        return self._listening


    @property
    def speaking(self):
        return self._speaking


    def start_listening(self):

        if self._listening:
            return


        self._listening = True


        self.events.emit(
            VOICE_STARTED
        )


    def stop_listening(self):

        if not self._listening:
            return


        self._listening = False


        self.events.emit(
            VOICE_STOPPED
        )


    def start_speaking(self):

        if self._speaking:
            return


        self._speaking = True


        self.events.emit(
            SPEAKING_STARTED
        )


    def stop_speaking(self):

        if not self._speaking:
            return


        self._speaking = False


        self.events.emit(
            SPEAKING_STOPPED
        )
