class CommandHandler:
    VALID_COMMANDS = {
        "USER_MESSAGE",
        "VOICE_START",
        "VOICE_STOP",
        "STOP",
        "EXIT",
        "OPEN_MEMORY",
        "OPEN_PLUGINS",
        "LOAD_MEMORY",
        "SAVE_MEMORY",
    }

    def __init__(self):
        pass

    async def handle(self, event, data=None):
        if event not in self.VALID_COMMANDS:
            return {
                "command": "UNKNOWN",
                "event": event,
                "data": data,
            }

        return {
            "command": event,
            "data": data,
        }
