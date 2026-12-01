import getpass
import platform
import socket
import subprocess
from typing import Dict, Any


class SystemTool:
    """
    ابزار انجام عملیات سیستمی.
    """

    def run(
        self,
        action: str,
        **kwargs,
    ) -> Dict[str, Any]:

        actions = {
            "shutdown": self.shutdown,
            "restart": self.restart,
            "sleep": self.sleep,
            "lock": self.lock,
            "info": self.info,
        }

        if action not in actions:
            raise ValueError(f"Unknown action: {action}")

        return actions[action](**kwargs)

    def shutdown(self):
        subprocess.Popen(["shutdown", "/s", "/t", "0"])
        return {"success": True}


    def restart(self):
        subprocess.Popen(["shutdown", "/r", "/t", "0"])
        return {"success": True}


    def sleep(self):
        subprocess.Popen(
            [
                "rundll32.exe",
                "powrprof.dll,SetSuspendState",
                "0,1,0",
            ]
        )
        return {"success": True}


    def lock(self):
        subprocess.Popen(
            [
                "rundll32.exe",
                "user32.dll,LockWorkStation",
            ]
        )
        return {"success": True}


    def info(self):
        return {
            "success": True,
            "data": {
                "username": getpass.getuser(),
                "computer": socket.gethostname(),
                "os": platform.system(),
                "release": platform.release(),
                "version": platform.version(),
                "architecture": platform.machine(),
                "processor": platform.processor(),
            },
        }