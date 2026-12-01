import json
import os
from datetime import datetime

class Memory:

    def __init__(self):

        self.data_dir = "data"

        self.short_memory_file = os.path.join(
            self.data_dir,
            "short_memory.json"
        )

        self.long_memory_file = os.path.join(
            self.data_dir,
            "memory.json"
        )

        self.task_memory_file = os.path.join(
            self.data_dir,
            'task_memory.json'
        )

        self.max_messages = 20

        self._initialize()

    def _initialize(self):

        os.makedirs(self.data_dir, exist_ok=True)

        for file in (
            self.short_memory_file,
            self.long_memory_file,
            self.task_memory_file,
        ):

            if not os.path.exists(file):
                with open(file, "w", encoding="utf-8") as f:
                    json.dump([], f, ensure_ascii=False, indent=4)

    def _load_json(self, path):

        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def _save_json(self, path, data):

        with open(path, "w", encoding="utf-8") as f:
            json.dump(
                data,
                f,
                ensure_ascii=False,
                indent=4
            )

    # ---------- Short Memory ----------

    def get_short_memory(self):

        return self._load_json(self.short_memory_file)

    def add_message(self, role, content):

        memory = self.get_short_memory()

        memory.append(
            {
                "role": role,
                "content": content
            }
        )

        memory = memory[-self.max_messages:]

        self._save_json(
            self.short_memory_file,
            memory
        )

    def clear_short_memory(self):

        self._save_json(
            self.short_memory_file,
            []
        )

    # ---------- Long Memory ----------

    def get_long_memory(self):

        return self._load_json(self.long_memory_file)

    def add_long_memory(self, text):

        memory = self.get_long_memory()

        if text not in memory:
            memory.append(text)

        self._save_json(
            self.long_memory_file,
            memory
        )

    def update_long_memory(
        self,
        user_message: str,
        assistant_message: str,
        llm
    ):

        current_memory = "\n".join(self.get_long_memory())

        prompt = f"""
        You are responsible for Jarvis's long-term memory.

        Current Long-Term Memory:

        {current_memory}

        Store only information that will still be useful in future conversations.

        Examples:
        - User's name
        - Preferences
        - Personal information
        - Ongoing projects
        - Long-term goals

        Do NOT store:
        - Temporary requests
        - Greetings
        - Small talk
        - One-time questions

        Never repeat an existing memory.

        If the information already exists in Current Long-Term Memory,
        reply with exactly:

        NO

        Otherwise write one memory per line.

        Conversation:

        User:
        {user_message}

        Assistant:
        {assistant_message}
        """
        response = llm.chat(
            [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        )

        response = response.strip()

        if response == "NO":
            return

        memories = self.get_long_memory()

        new_memories = []

        for line in response.splitlines():

            line = line.strip()

            if not line:
                continue

            if line not in memories:

                memories.append(line)
                new_memories.append(line)

        self._save_json(
            self.long_memory_file,
            memories
        )

        if new_memories:

            print("\n🧠 Memory Updated")

            for item in new_memories:
                print(f"+ {item}")

            print()

    # ---------- Task Memory ----------
    def get_task_memory(self):

        return self._load_json(self.task_memory_file)
    
    def clear_task_memory(self):

        self._save_json(
            self.task_memory_file,
            []
        )
    
    def add_task(
        self,
        tool,
        action,
        arguments,
        result,
    ):

        tasks = self.get_task_memory()

        tasks.append(
            {
                "id": len(tasks) + 1,
                "time": datetime.now().isoformat(),
                "tool": tool,
                "action": action,
                "arguments": arguments,
                "result": result,
            }
        )

        tasks = tasks[-50:]

        self._save_json(
            self.task_memory_file,
            tasks,
        )