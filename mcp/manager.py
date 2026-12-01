from .client import MCPClient
from .registry import MCPRegistry

from tools import (
    FileSystemTool,
    TerminalTool,
    BrowserTool,
    PythonTool,
    SystemTool,
)


class MCPManager:
    """
    قلب سیستم MCP

    Router فقط با این کلاس صحبت می‌کند.
    """

    def __init__(self):

        self.client = MCPClient()
        self.registry = MCPRegistry()

    def connect(self) -> bool:
        """
        اتصال به MCP و ثبت Toolها
        """

        connected = self.client.connect()

        if not connected:
            return False

        self.register_tool(
            "filesystem",
            FileSystemTool(),
        )

        self.register_tool(
            "terminal",
            TerminalTool(),
        )

        self.register_tool(
            "browser",
            BrowserTool(),
        )

        self.register_tool(
            "python",
            PythonTool(),
        )

        self.register_tool(
            "system",
            SystemTool(),
        )

        return True

    def disconnect(self) -> None:
        """
        قطع اتصال
        """

        self.client.disconnect()

    def register_tool(
        self,
        name: str,
        tool,
    ) -> None:
        """
        ثبت Tool جدید
        """

        self.registry.register(
            name,
            tool,
        )

    def execute(
        self,
        tool: str,
        action: str,
        **kwargs,
    ):
        """
        اجرای Tool
        """

        tool_instance = self.registry.get(tool)

        if tool_instance is None:
            return {
                "success": False,
                "error": f"Unknown tool: {tool}",
            }

        try:

            return tool_instance.run(
                action=action,
                **kwargs,
            )

        except Exception as e:

            return {
                "success": False,
                "error": str(e),
            }

    def list_tools(self):
        """
        لیست Toolهای ثبت شده
        """

        return self.registry.list_tools()