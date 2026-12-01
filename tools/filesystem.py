from pathlib import Path
from typing import Any, Dict


class FileSystemTool:
    """
    Tool مدیریت فایل‌ها و پوشه‌ها.
    """

    def run(self, action: str, **kwargs) -> Dict[str, Any]:

        actions = {
            "create_file": self.create_file,
            "read_file": self.read_file,
            "write_file": self.write_file,
            "delete_file": self.delete_file,
            "create_folder": self.create_folder,
            "delete_folder": self.delete_folder,
            "exists": self.exists,
        }

        if action not in actions:
            return {
                "success": False,
                "error": f"Unknown action: {action}",
            }

        try:
            return actions[action](**kwargs)

        except Exception as e:
            return {
                "success": False,
                "error": str(e),
            }

    def create_file(self, path: str, content: str = "") -> Dict[str, Any]:

        file = Path(path)

        file.parent.mkdir(parents=True, exist_ok=True)

        file.write_text(content, encoding="utf-8")

        return {
            "success": True,
            "data": str(file),
        }

    def read_file(self, path: str) -> Dict[str, Any]:

        text = Path(path).read_text(encoding="utf-8")

        return {
            "success": True,
            "data": text,
        }

    def write_file(self, path: str, content: str) -> Dict[str, Any]:

        Path(path).write_text(content, encoding="utf-8")

        return {
            "success": True,
            "data": path,
        }

    def delete_file(self, path: str) -> Dict[str, Any]:

        file = Path(path)

        if file.exists():

            file.unlink()

            return {
                "success": True,
                "data": True,
            }

        return {
            "success": False,
            "error": "File not found.",
        }

    def create_folder(self, path: str) -> Dict[str, Any]:

        folder = Path(path)

        folder.mkdir(parents=True, exist_ok=True)

        return {
            "success": True,
            "data": str(folder),
        }

    def delete_folder(self, path: str) -> Dict[str, Any]:

        folder = Path(path)

        if folder.exists():

            folder.rmdir()

            return {
                "success": True,
                "data": True,
            }

        return {
            "success": False,
            "error": "Folder not found.",
        }

    def exists(self, path: str) -> Dict[str, Any]:

        return {
            "success": True,
            "data": Path(path).exists(),
        }