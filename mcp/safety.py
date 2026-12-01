from dataclasses import dataclass


@dataclass
class SafetyResult:
    allowed: bool
    requires_confirmation: bool
    reason: str = ""


class SafetyManager:
    """
    مدیریت بررسی‌های امنیتی قبل از اجرای Toolها.
    """

    def __init__(self):
        self.high_risk_tools = {
            "delete_file",
            "delete_folder",
            "shutdown",
            "restart",
            "format_disk",
        }

    def check(self, tool_name: str) -> SafetyResult:
        """
        بررسی اولیه ریسک Tool.
        """

        if tool_name in self.high_risk_tools:
            return SafetyResult(
                allowed=False,
                requires_confirmation=True,
                reason="This operation requires user confirmation."
            )

        return SafetyResult(
            allowed=True,
            requires_confirmation=False,
        )