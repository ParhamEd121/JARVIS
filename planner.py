from mcp import MCPManager
from llm import LLM
from memory_manager import MemoryManager
from rewriter import Rewriter
from safety import Safety
from utils import (
    load_prompt,
    safe_json,
    info,
)


class Planner:
    """
    مسئول تبدیل درخواست‌های پیچیده
    به چند مرحله قابل اجرا.
    """

    def __init__(self):

        self.llm = LLM()

        self.memory = MemoryManager()

        self.safety = Safety()

        self.rewriter = Rewriter()

        self.manager = MCPManager()
        self.manager.connect()

    def plan(self, message: str) -> dict:

        prompt = load_prompt("planner")

        memory_context = self.memory.build_context()

        messages = [
            {
                "role": "system",
                "content": prompt,
            }
        ]

        messages.extend(memory_context)

        messages.append(
            {
                "role": "user",
                "content": message,
            }
        )

        response = self.llm.chat(messages)

        info("Planner generated plan.")

        return safe_json(response)

    def execute_plan(
        self,
        plan: dict,
        user_message: str,
    ):

        if plan.get("type") != "plan":
            return plan

        results = []

        for step in plan.get("steps", []):

            tool = step.get("tool")

            arguments = step.get(
                "arguments",
                {},
            ).copy()

            action = arguments.pop(
                "action",
                None,
            )

            safety_message = f"""
Tool: {tool}
Action: {action}
Arguments: {arguments}
"""

            safe = self.safety.check(
                safety_message
            )

            if not safe["allowed"]:
                return safe["reason"]

            result = self.manager.execute(
                tool=tool,
                action=action,
                **arguments,
            )

            # -------------------------------
            # Task Memory
            # -------------------------------

            self.memory.add_task(
                tool=tool,
                action=action,
                arguments=arguments,
                result=result,
            )

            results.append(
                {
                    "tool": tool,
                    "result": result,
                }
            )

            if not result.get(
                "success",
                False,
            ):

                return {
                    "success": False,
                    "failed_step": tool,
                    "results": results,
                }

        # -------------------------------
        # Rewrite final result
        # -------------------------------

        reply = self.rewriter.rewrite(
            user_message,
            {
                "success": True,
                "results": results,
            },
        )

        return reply

    def execute(
        self,
        message: str,
    ):

        plan = self.plan(message)

        if not isinstance(
            plan,
            dict,
        ):

            return {
                "success": False,
                "error": "Invalid planner response.",
            }

        return self.execute_plan(
            plan,
            message,
        )