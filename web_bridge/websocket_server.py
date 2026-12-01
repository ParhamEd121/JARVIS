import asyncio
import json
import websockets

from .signals import ERROR


class WebSocketServer:

    def __init__(
        self,
        host="127.0.0.1",
        port=8765
    ):
        self.host = host
        self.port = port

        self.clients = set()
        self.server = None

        self._running = False

        self.on_client_connected = None
        self.on_message = None


    # =========================================
    # CLIENT CONNECTED
    # =========================================

    async def _handler(self, websocket):

        self.clients.add(websocket)

        print(
            f"[WebSocket] Client connected "
            f"({len(self.clients)})"
        )


        if self.on_client_connected:

            await self.on_client_connected(
                websocket
            )


        try:

            async for message in websocket:

                await self._handle_message(
                    websocket,
                    message
                )


        except websockets.exceptions.ConnectionClosed:

            pass


        finally:

            self.clients.discard(
                websocket
            )

            print(
                f"[WebSocket] Client disconnected "
                f"({len(self.clients)})"
            )


    # =========================================
    # HANDLE MESSAGE
    # =========================================

    async def _handle_message(
        self,
        websocket,
        message
    ):

        try:

            data = json.loads(
                message
            )


        except json.JSONDecodeError:

            await self.send_to(
                websocket,
                ERROR,
                {
                    "message": "Invalid JSON"
                }
            )

            return


        event = data.get("type")
        payload = data.get("data")


        if not event:

            return


        print(
            f"[WebSocket] Received: {event}"
        )


        if self.on_message:

            await self.on_message(
                event,
                payload
            )


    # =========================================
    # START
    # =========================================

    async def start(self):

        if self._running:

            return


        self.server = await websockets.serve(
            self._handler,
            self.host,
            self.port
        )


        self._running = True


        print(
            f"[WebSocket] "
            f"ws://{self.host}:{self.port}"
        )


    # =========================================
    # STOP
    # =========================================

    async def stop(self):

        if not self._running:

            return


        self._running = False


        for client in list(
            self.clients
        ):

            try:

                await client.close()

            except Exception:

                pass


        self.clients.clear()


        if self.server:

            self.server.close()

            await self.server.wait_closed()

            self.server = None


        print(
            "[WebSocket] Server stopped"
        )


    # =========================================
    # SEND TO ONE CLIENT
    # =========================================

    async def send_to(
        self,
        websocket,
        event_type,
        data=None
    ):

        payload = {
            "type": event_type,
            "data": data
        }


        await websocket.send(
            json.dumps(
                payload,
                ensure_ascii=False
            )
        )


    # =========================================
    # BROADCAST
    # =========================================

    async def broadcast(
        self,
        event_type,
        data=None
    ):

        if not self.clients:

            return


        payload = {
            "type": event_type,
            "data": data
        }


        message = json.dumps(
            payload,
            ensure_ascii=False
        )


        disconnected = []


        for client in list(
            self.clients
        ):

            try:

                await client.send(
                    message
                )


            except Exception:

                disconnected.append(
                    client
                )


        for client in disconnected:

            self.clients.discard(
                client
            )


    # =========================================
    # PROPERTIES
    # =========================================

    @property
    def running(self):

        return self._running


    @property
    def client_count(self):

        return len(
            self.clients
        )
