import os
import subprocess
import time
import urllib.request

import webview


class UILauncher:

    def __init__(
        self,
        frontend_path="frontend",
        host="127.0.0.1",
        port=5173,
    ):
        self.frontend_path = os.path.abspath(
            frontend_path
        )

        self.host = host
        self.port = port

        self.url = (
            f"http://{self.host}:{self.port}"
        )

        self.vite_process = None
        self.window = None

    def start_vite(self):
        if self.vite_process is not None:
            return

        print("[UI] Starting Vite...")

        self.vite_process = subprocess.Popen(
            [
                "npx",
                "vite",
                "--host",
                self.host,
                "--port",
                str(self.port),
            ],
            cwd=self.frontend_path,
            shell=True,
        )

    def wait_for_vite(
        self,
        timeout=30,
    ):
        print("[UI] Waiting for Vite...")

        start_time = time.time()

        while time.time() - start_time < timeout:

            try:
                urllib.request.urlopen(
                    self.url,
                    timeout=1,
                )

                print(
                    f"[UI] Vite ready: {self.url}"
                )

                return True

            except Exception:
                time.sleep(0.5)

        print(
            "[UI] Vite did not start "
            "within the timeout."
        )

        return False

    def create_window(self):

        print("[UI] Creating desktop window...")

        self.window = webview.create_window(
            "JARVIS",
            self.url,
            fullscreen=True,
        )
        return self.window

    def close_window(self):
        """Close the pywebview window; run safely from the command thread."""
        window = self.window
        if window is None:
            return

        try:
            window.destroy()
        except Exception as error:
            print(f"[UI] Window close error: {error}")

    def stop_vite(self):

        if self.vite_process is None:
            return

        print("[UI] Stopping Vite...")

        try:
            if os.name == "nt":
                # Vite is launched through the Windows shell; terminate its
                # complete process tree so node.exe is not left behind.
                subprocess.run(
                    [
                        "taskkill",
                        "/PID",
                        str(self.vite_process.pid),
                        "/T",
                        "/F",
                    ],
                    capture_output=True,
                    check=False,
                )
            else:
                self.vite_process.terminate()
                self.vite_process.wait(timeout=5)

        except Exception:
            try:
                self.vite_process.kill()
            except Exception:
                pass

        self.vite_process = None
        self.window = None

    def run(self):

        try:

            self.start_vite()

            if not self.wait_for_vite():
                return

            self.create_window()

            print("[UI] Desktop UI started.")

            webview.start()

        finally:

            self.stop_vite()

            print("[UI] Desktop UI stopped.")


if __name__ == "__main__":

    launcher = UILauncher()

    launcher.run()