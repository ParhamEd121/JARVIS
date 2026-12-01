from llm import LLM
from planner import Planner
from safety import Safety
from memory_manager import MemoryManager
from rewriter import Rewriter
from mcp import MCPManager
from utils import (
    load_prompt,
    safe_json,
    info,
    error,
)


class Router:

    def __init__(self):

        self.llm = LLM()

        self.manager = MCPManager()

        self.rewriter = Rewriter()

        self.memory_manager = MemoryManager()

        self.planner = Planner()

        self.manager.connect()

        self.safety = Safety()

        self.pending_action = None

    def decide(self, message: str) -> dict:

        prompt = load_prompt("router")

        memory_context = self.memory_manager.build_context()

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

        return safe_json(response)

    def handle(self, message: str):

        # --------------------------------------------------
        # Pending Confirmation
        # --------------------------------------------------

        if self.pending_action:

            confirm = message.lower().strip()

            yes_words = [
            "yes",
            "yeah",
            "ok",
            "okay",
            "sure",
            "do it",
            "confirm",
            "allowed",
            ]

            no_words = [
            "no",
            "cancel",
            "stop",
            "don't",
            ]

            has_yes = any(word in confirm for word in yes_words)
            has_no = any(word in confirm for word in no_words)

            if has_yes and not has_no:

                pending = self.pending_action

                self.pending_action = None

                result = self.manager.execute(
                    tool=pending["tool"],
                    action=pending["action"],
                    **pending["arguments"],
                )

                self.memory_manager.add_task(
                    tool=pending["tool"],
                    action=pending["action"],
                    arguments=pending["arguments"],
                    result=result,
                )

                reply = self.rewriter.rewrite(
                    message,
                    result,
                )

                self.memory_manager.add_message(
                    "assistant",
                    reply,
                )

                self.memory_manager.update_long_memory(
                    message,
                    reply,
                    self.llm,
                )

                return reply

            elif has_no and not has_yes:

                self.pending_action = None

                reply = "Cancelled."

                self.memory_manager.add_message(
                    "assistant",
                    reply,
                )

                return reply

            else:

                return "Please answer yes or no."

        # --------------------------------------------------
        # User Message
        # --------------------------------------------------

        info(f"User: {message}")

        self.memory_manager.add_message(
            "user",
            message,
        )

        # --------------------------------------------------
        # Router Decision
        # --------------------------------------------------

        decision = self.decide(message)

        if decision.get("intent") == "deny":

            info("Router -> Safety Denied")

            reply = decision.get("response")

            self.memory_manager.add_message(
                "assistant",
                reply,
            )

            self.memory_manager.update_long_memory(
                    message,
                    reply,
                    self.llm,
                )

            return reply

        intent = decision.get("intent")

        # --------------------------------------------------
        # Planner
        # --------------------------------------------------

        if intent == "plan":

            info("Router -> Planner")

            reply = self.planner.execute(message)

            self.memory_manager.add_message(
                "assistant",
                reply,
            )

            self.memory_manager.update_long_memory(
                    message,
                    reply,
                    self.llm,
                )

            return reply

        # --------------------------------------------------
        # Chat
        # --------------------------------------------------

        if intent == "chat":

            info("Router -> Chat")

            reply = decision.get("response")

            self.memory_manager.add_message(
                "assistant",
                reply,
            )   

            self.memory_manager.update_long_memory(
                    message,
                    reply,
                    self.llm,
                )

            return reply

        # --------------------------------------------------
        # Tool
        # --------------------------------------------------

        if intent == "tool":

            tool = decision.get("tool")

            arguments = decision.get(
                "arguments",
                {},
            )

            action = arguments.pop(
                "action",
                None,
            )

            info(
                f"Router -> Tool ({tool}:{action})"
            )

            safety_message = f"""
    Tool: {tool}
    Action: {action}
    Arguments: {arguments}
    """

            safe = self.safety.check(
                safety_message
            )

            # --------------------------------------------------
            # Safety
            # --------------------------------------------------

            if not safe["allowed"]:

                if safe["reason"] == "confirmation_required":

                    self.pending_action = {
                        "tool": tool,
                        "action": action,
                        "arguments": arguments,
                    }

                reply = safe["reason"]

                self.memory_manager.add_message(
                    "assistant",
                    reply,
                )

                self.memory_manager.update_long_memory(
                    message,
                    reply,
                    self.llm,
                )

                return reply

            # --------------------------------------------------
            # Execute Tool
            # --------------------------------------------------

            result = self.manager.execute(
                tool=tool,
                action=action,
                **arguments,
            )

            # --------------------------------------------------
            # Task Memory
            # --------------------------------------------------

            self.memory_manager.add_task(
                tool=tool,
                action=action,
                arguments=arguments,
                result=result,
            )

            # --------------------------------------------------
            # Rewrite Result
            # --------------------------------------------------

            reply = self.rewriter.rewrite(
                message,
                result,
            )

            self.memory_manager.add_message(
                "assistant",
                reply,
            )

            self.memory_manager.update_long_memory(
                    message,
                    reply,
                    self.llm,
                )

            return reply

        # --------------------------------------------------
        # Invalid Router Response
        # --------------------------------------------------

        error("Router -> Invalid JSON")

        return {
            "success": False,
            "error": "Invalid router response.",
        }