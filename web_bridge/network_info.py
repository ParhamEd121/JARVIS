import socket
import time

import psutil


class NetworkInfo:

    # =========================================
    # CONFIG
    # =========================================

    PING_HOST = "1.1.1.1"
    PING_PORT = 53
    PING_TIMEOUT = 2


    # =========================================
    # IP
    # =========================================

    def get_ip(self):

        sock = None

        try:

            sock = socket.socket(
                socket.AF_INET,
                socket.SOCK_DGRAM
            )

            sock.connect(
                (
                    self.PING_HOST,
                    80
                )
            )

            return sock.getsockname()[0]

        except Exception:

            return "UNKNOWN"

        finally:

            if sock:

                sock.close()


    # =========================================
    # PING
    # =========================================

    def ping(
        self,
        host=None
    ):

        if host is None:

            host = self.PING_HOST


        start = time.perf_counter()

        try:

            socket.create_connection(
                (
                    host,
                    self.PING_PORT
                ),
                timeout=self.PING_TIMEOUT
            )

            elapsed = (
                time.perf_counter() - start
            ) * 1000

            return round(
                elapsed,
                2
            )

        except OSError:

            return None


    # =========================================
    # NETWORK COUNTERS
    # =========================================

    def get_counters(self):

        counters = psutil.net_io_counters()

        return {
            "bytes_sent": counters.bytes_sent,
            "bytes_received": counters.bytes_recv,
        }


    # =========================================
    # STATUS
    # =========================================

    def get_status(self):

        latency = self.ping()

        counters = self.get_counters()

        return {
            "ip": self.get_ip(),

            "ping": latency,

            "online": latency is not None,

            "bytes_sent": counters[
                "bytes_sent"
            ],

            "bytes_received": counters[
                "bytes_received"
            ],
        }