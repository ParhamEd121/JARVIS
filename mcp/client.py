from typing import Any, Dict, List


class MCPClient:
    """
    MCP Client

    مسئول برقراری ارتباط با MCP Server.
    این کلاس هیچ تصمیمی نمی‌گیرد و فقط درخواست‌ها را ارسال می‌کند.
    """

    def __init__(self):
        self.connected = False

    def connect(self) -> bool:
        """
        اتصال به MCP Server
        """

        self.connected = True
        return self.connected

    def disconnect(self) -> None:
        """
        قطع اتصال
        """

        self.connected = False

    def is_connected(self) -> bool:
        """
        بررسی وضعیت اتصال
        """

        return self.connected

    def list_tools(self) -> List[str]:
        """
        لیست Toolهای موجود

        فعلاً خالی است.
        بعداً از MCP Server خوانده می‌شود.
        """

        return []

    def call_tool(
        self,
        tool_name: str,
        arguments: Dict[str, Any],
    ) -> Dict[str, Any]:
        """
        اجرای Tool

        فعلاً فقط اسکلت متد است.
        """

        raise NotImplementedError(
            "Tool calling is not implemented yet."
        )