import asyncio

from web_bridge import (
    EventBus,
    CoreState,
    SystemInfo,
    NetworkInfo,
    ChatBridge,
    VoiceBridge,
    QuickAccess,
    WebSocketServer,
)

from web_bridge.signals import (
    JARVIS_MESSAGE,
    NETWORK_UPDATE,
    SPEAKING_STARTED,
    SPEAKING_STOPPED,
    STATE_CHANGED,
    SYSTEM_UPDATE,
    USER_TRANSCRIPTION,
    VOICE_STARTED,
    VOICE_STOPPED,
    OPERATION_STARTED,
    OPERATION_FINISHED,
)

from web_bridge.command_handler import CommandHandler


class UIManager:

    def __init__(self):

        self.events = EventBus()

        self.core = CoreState(
            self.events
        )

        self.system = SystemInfo()

        self._system_task = None

        self.network = NetworkInfo()
        self._network_info = None

        self.chat = ChatBridge(
            self.events
        )

        self.voice = VoiceBridge(
            self.events
        )

        self.quick_access = QuickAccess(
            self.events
        )

        self.command_handler = CommandHandler()

        self.command_callback = None

        self.websocket = WebSocketServer()

        self.websocket.on_client_connected = (
            self._on_client_connected
        )

        self.websocket.on_message = (
            self._on_ui_message
        )

        self._running = False
        self._loop = None

        # =====================================
        # EVENT SUBSCRIPTIONS
        # =====================================

        self.events.subscribe(
            STATE_CHANGED,
            self._on_event
        )

        self.events.subscribe(
            VOICE_STARTED,
            self._on_event
        )

        self.events.subscribe(
            VOICE_STOPPED,
            self._on_event
        )

        self.events.subscribe(
            SPEAKING_STARTED,
            self._on_event
        )

        self.events.subscribe(
            SPEAKING_STOPPED,
            self._on_event
        )

    # =========================================
    # EVENT → WEBSOCKET
    # =========================================

    def _on_event(self, event):

        if not self._loop:
            return

        if not self._running:
            return

        asyncio.run_coroutine_threadsafe(
            self.websocket.broadcast(
                event.event,
                event.data
            ),
            self._loop
        )

    # =========================================
    # CLIENT CONNECT
    # =========================================

    async def _on_client_connected(
        self,
        websocket
    ):

        try:

            network_info = (
                self.get_network_info()
            )

            await self.websocket.send_to(
                websocket,
                NETWORK_UPDATE,
                network_info
            )

        except Exception as error:

            print(
                f"[UI] Initial network update error: {error}"
            )

    # =========================================
    # UI → PYTHON
    # =========================================

    async def _on_ui_message(
        self,
        event,
        data
    ):

        print(
            f"[UI] Command received: {event}"
        )

        if data is not None:

            print(
                f"[UI] Command data: {data}"
            )

        command = await self.command_handler.handle(
            event,
            data
        )

        print(
            f"[UI] Parsed command: "
            f"{command.get('command')}"
        )

        if self.command_callback:

            # Run synchronous command work outside the asyncio event loop so
            # STOP and WebSocket messages can still be received while JARVIS
            # is thinking or speaking.
            await asyncio.to_thread(
                self.command_callback,
                command
            )

    # =========================================
    # COMMAND CALLBACK
    # =========================================

    def set_command_callback(
        self,
        callback
    ):

        self.command_callback = callback

    # =========================================
    # START
    # =========================================

    async def start(self):

        if self._running:
            return

        self._loop = (
            asyncio.get_running_loop()
        )

        await self.websocket.start()

        self._running = True

        self._system_task = (
            asyncio.create_task(
                self._system_update_loop()
            )
        )

        print(
            "[UI] Frontend bridge started"
        )

    # =========================================
    # STOP
    # =========================================

    async def stop(self):

        if not self._running:
            return

        if self._system_task:

            self._system_task.cancel()

            try:

                await self._system_task

            except asyncio.CancelledError:

                pass

            self._system_task = None

        await self.websocket.stop()

        self._running = False

        self._loop = None

        print(
            "[UI] Frontend bridge stopped"
        )

    # =========================================
    # STATE
    # =========================================

    @property
    def running(self):

        return self._running

    def set_state(
        self,
        state
    ):

        self.core.set_state(
            state
        )


    def send_event(self, event_type, data=None):
        """Broadcast a UI signal from any thread."""
        if not self._loop or not self._running:
            return

        asyncio.run_coroutine_threadsafe(
            self.websocket.broadcast(event_type, data),
            self._loop,
        )

    # =========================================
    # OUTGOING JARVIS MESSAGE
    # =========================================

    def send_message(
        self,
        message
    ):

        if not self._loop:
            return

        if not self._running:
            return

        asyncio.run_coroutine_threadsafe(
            self.websocket.broadcast(
                JARVIS_MESSAGE,
                {
                    "message": str(message)
                }
            ),
            self._loop
        )

    # =========================================
    # OUTGOING USER TRANSCRIPTION
    # =========================================

    def send_user_transcription(
        self,
        message
    ):

        if not self._loop:
            return

        if not self._running:
            return

        asyncio.run_coroutine_threadsafe(
            self.websocket.broadcast(
                USER_TRANSCRIPTION,
                {
                    "message": str(message)
                }
            ),
            self._loop
        )

    # =========================================
    # INCOMING USER MESSAGE
    # =========================================

    def receive_message(
        self,
        message
    ):

        self.chat.user_message(
            message
        )

    # =========================================
    # VOICE
    # =========================================

    def start_listening(self):

        self.voice.start_listening()

    def stop_listening(self):

        self.voice.stop_listening()

    def start_speaking(self):

        self.voice.start_speaking()

    def stop_speaking(self):

        self.voice.stop_speaking()

    # =========================================
    # SYSTEM
    # =========================================

    def get_system_info(self):

        return self.system.get_all()

    # =========================================
    # NETWORK
    # =========================================

    def get_network_info(self):

        if self._network_info is None:

            print(
                "[UI] Getting network info..."
            )

            self._network_info = (
                self.network.get_status()
            )

            print(
                "[UI] Network info:",
                self._network_info
            )

        return self._network_info

    # =========================================
    # QUICK ACCESS
    # =========================================

    def open_memory(self):

        self.quick_access.open_memory()

    def open_plugins(self):

        self.quick_access.open_plugins()

    # =========================================
    # SYSTEM UPDATE
    # =========================================

    async def send_system_info(self):

        await self.websocket.broadcast(
            SYSTEM_UPDATE,
            self.get_system_info()
        )

    # =========================================
    # NETWORK UPDATE
    # =========================================

    async def send_network_info(self):

        await self.websocket.broadcast(
            NETWORK_UPDATE,
            self.get_network_info()
        )

    # =========================================
    # UPDATE LOOP
    # =========================================

    async def _system_update_loop(self):

        while self._running:

            try:

                await self.send_system_info()

            except Exception as error:

                print(
                    f"[UI] System update error: {error}"
                )

            await asyncio.sleep(1)