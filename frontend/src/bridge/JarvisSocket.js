class JarvisSocket {

    constructor() {

        this.socket = null;

        this.listeners = new Map();

        this.url = "ws://127.0.0.1:8765";

        this.reconnectDelay = 2000;

        this.connectionId = 0;

        this.reconnectTimer = null;

        this.manualClose = false;
    }


    // =========================================
    // CONNECT
    // =========================================

    connect() {

        if (
            this.socket &&
            (
                this.socket.readyState === WebSocket.OPEN ||
                this.socket.readyState === WebSocket.CONNECTING
            )
        ) {
            return;
        }


        this.manualClose = false;

        const connectionId =
            ++this.connectionId;


        const socket =
            new WebSocket(
                this.url
            );


        this.socket = socket;


        // =====================================
        // OPEN
        // =====================================

        socket.onopen = () => {

            if (
                connectionId !==
                this.connectionId
            ) {
                return;
            }


            console.log(
                "[JarvisSocket] Connected"
            );


            this.emit(
                "CONNECTION_CHANGED",
                {
                    connected: true
                }
            );
        };


        // =====================================
        // MESSAGE
        // =====================================

        socket.onmessage = (event) => {

            if (
                connectionId !==
                this.connectionId
            ) {
                return;
            }


            try {

                const message =
                    JSON.parse(
                        event.data
                    );


                const type =
                    message.type;


                const data =
                    message.data;


                if (!type) {
                    return;
                }


                this.emit(
                    type,
                    data
                );


            } catch (error) {

                console.error(
                    "[JarvisSocket] "
                    + "Invalid message:",
                    error
                );
            }
        };


        // =====================================
        // CLOSE
        // =====================================

        socket.onclose = () => {

            if (
                connectionId !==
                this.connectionId
            ) {
                return;
            }


            console.log(
                "[JarvisSocket] Disconnected"
            );


            this.socket = null;


            this.emit(
                "CONNECTION_CHANGED",
                {
                    connected: false
                }
            );


            if (!this.manualClose) {

                this.scheduleReconnect();
            }
        };


        // =====================================
        // ERROR
        // =====================================

        socket.onerror = (error) => {

            if (
                connectionId !==
                this.connectionId
            ) {
                return;
            }


            console.error(
                "[JarvisSocket] Error:",
                error
            );
        };
    }


    // =========================================
    // RECONNECT
    // =========================================

    scheduleReconnect() {

        if (this.reconnectTimer) {
            return;
        }


        this.reconnectTimer =
            setTimeout(() => {

                this.reconnectTimer = null;

                this.connect();

            }, this.reconnectDelay);
    }


    // =========================================
    // DISCONNECT
    // =========================================

    disconnect() {

        this.manualClose = true;

        this.connectionId++;


        if (this.reconnectTimer) {

            clearTimeout(
                this.reconnectTimer
            );

            this.reconnectTimer = null;
        }


        if (this.socket) {

            this.socket.close();

            this.socket = null;
        }
    }


    // =========================================
    // SEND
    // =========================================

    send(type, data = null) {

        if (
            !this.socket ||
            this.socket.readyState !== WebSocket.OPEN
        ) {

            console.warn(
                "[JarvisSocket] "
                + "Cannot send - disconnected"
            );

            return false;
        }


        this.socket.send(
            JSON.stringify({
                type,
                data
            })
        );


        return true;
    }


    // =========================================
    // SUBSCRIBE
    // =========================================

    on(type, callback) {

        if (
            typeof callback !== "function"
        ) {
            return () => {};
        }


        if (
            !this.listeners.has(type)
        ) {

            this.listeners.set(
                type,
                new Set()
            );
        }


        const listeners =
            this.listeners.get(type);


        listeners.add(
            callback
        );


        return () => {

            listeners.delete(
                callback
            );
        };
    }


    // =========================================
    // EMIT
    // =========================================

    emit(type, data = null) {

        const listeners =
            this.listeners.get(type);


        if (!listeners) {
            return;
        }


        for (
            const callback
            of listeners
        ) {

            try {

                callback(data);

            } catch (error) {

                console.error(
                    "[JarvisSocket] "
                    + `Listener error (${type}):`,
                    error
                );
            }
        }
    }
}


const jarvisSocket =
    new JarvisSocket();


export default jarvisSocket;