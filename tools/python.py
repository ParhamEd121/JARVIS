import subprocess
import tempfile
import os
from typing import Dict, Any


class PythonTool:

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

            return {
                "success": False,
                "error": f"Unknown action: {action}"
            }

        try:

            return actions[action](**kwargs)

        except Exception as e:

            return {
                "success": False,
                "error": str(e)
            }

    def execute(
        self,
        code: str,
        timeout: int = 300,
    ) -> Dict[str, Any]:

        with tempfile.NamedTemporaryFile(
            mode="w",
            suffix=".py",
            delete=False,
            encoding="utf-8",
        ) as file:

            file.write(code)

            script_path = file.name

        try:

            process = subprocess.run(
                ["python", script_path],
                capture_output=True,
                text=True,
                timeout=timeout,
            )

            return {
                "success": process.returncode == 0,
                "stdout": process.stdout.strip(),
                "stderr": process.stderr.strip(),
                "returncode": process.returncode,
            }

        finally:

            if os.path.exists(script_path):

                os.remove(script_path)