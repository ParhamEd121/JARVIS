from typing import Dict, Any


class MCPRegistry:
    """
    Registry تمامی Toolهای پروژه.
    """

    def __init__(self):
        self._tools: Dict[str, Any] = {}

    def register(self, name: str, tool) -> None:
        self._tools[name] = tool

    def get(self, name: str):
        return self._tools.get(name)

    def exists(self, name: str) -> bool:
        return name in self._tools

    def list_tools(self) -> list[str]:
        return sorted(self._tools.keys())