import subprocess
from typing import Dict, Any


class TerminalTool:
    """
    اجرای دستورات CMD و PowerShell
    """

    def run(
        self,
        action: str,
        **kwargs,
    ) -> Dict[str, Any]:

        actions = {
            "run": self.execute,
            "execute": self.execute,
        }

        if action not in actions:
            raise ValueError(f"Unknown action: {action}")

        return actions[action](**kwargs)

    def execute(
        self,
        command: str,
        shell: str = "powershell",
        timeout: int = 60,
    ) -> Dict[str, Any]:

        if shell.lower() == "cmd":

            process = subprocess.run(
                command,
                shell=True,
                capture_output=True,
                text=True,
                timeout=timeout,
            )

        elif shell.lower() == "powershell":

            process = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-Command",
                    command,
                ],
                capture_output=True,
                text=True,
                timeout=timeout,
            )

        else:
            raise ValueError("Unsupported shell.")

        return {
            "success": process.returncode == 0,
            "stdout": process.stdout.strip(),
            "stderr": process.stderr.strip(),
            "returncode": process.returncode,
        }