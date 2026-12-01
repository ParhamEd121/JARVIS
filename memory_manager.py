from memory import Memory


class MemoryManager:

    def __init__(self):

        self.memory = Memory()

    # --------------------------------------------------
    # Context
    # --------------------------------------------------

    def get_context(self):

        short_memory = self.memory.get_short_memory()
        long_memory = self.memory.get_long_memory()
        task_memory = self.memory.get_task_memory()

        return {
            "short_memory": short_memory,
            "long_memory": long_memory,
            "task_memory": task_memory,
        }

    # --------------------------------------------------
    # Context for LLM
    # --------------------------------------------------

    def build_context(self):

        context = self.get_context()

        messages = []

        # ---------------- Short Memory ----------------

        for message in context["short_memory"]:

            messages.append(
                {
                    "role": message["role"],
                    "content": message["content"],
                }
            )

        # ---------------- Long Memory ----------------

        if context["long_memory"]:

            long_memory_text = "\n".join(
                f"- {item}"
                for item in context["long_memory"]
            )

            messages.insert(
                0,
                {
                    "role": "system",
                    "content": (
                        "Long-Term Memory:\n"
                        f"{long_memory_text}"
                    ),
                },
            )

        # ---------------- Task Memory ----------------

        if context["task_memory"]:

            task_lines = []

            for task in context["task_memory"]:

                task_lines.append(
                    (
                        f"Task #{task.get('id')}: "
                        f"tool={task.get('tool')}, "
                        f"action={task.get('action')}, "
                        f"arguments={task.get('arguments')}, "
                        f"result={task.get('result')}"
                    )
                )

            task_memory_text = "\n".join(task_lines)

            messages.insert(
                1,
                {
                    "role": "system",
                    "content": (
                        "Recent Task Memory:\n"
                        f"{task_memory_text}"
                    ),
                },
            )

        return messages

    # --------------------------------------------------
    # Short Memory
    # --------------------------------------------------

    def add_message(self, role, content):

        self.memory.add_message(
            role,
            content,
        )

    # --------------------------------------------------
    # Long Memory
    # --------------------------------------------------

    def update_long_memory(
        self,
        user_message,
        assistant_message,
        llm,
    ):

        self.memory.update_long_memory(
            user_message,
            assistant_message,
            llm,
        )

    # --------------------------------------------------
    # Task Memory
    # --------------------------------------------------

    def add_task(
        self,
        tool,
        action,
        arguments,
        result,
    ):

        self.memory.add_task(
            tool=tool,
            action=action,
            arguments=arguments,
            result=result,
        )

    # --------------------------------------------------
    # Clear Short Memory
    # --------------------------------------------------

    def clear_short_memory(self):

        self.memory.clear_short_memory()