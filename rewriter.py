from llm import LLM
from utils import load_prompt


class Rewriter:

    def __init__(self):

        self.llm = LLM()

    def rewrite(
        self,
        user_message: str,
        tool_result,
    ):

        prompt = load_prompt("rewriter")

        messages = [
            {
                "role": "system",
                "content": prompt,
            },
            {
                "role": "user",
                "content": f"""
User Request:

{user_message}


Raw Tool Result:

{tool_result}
""",
            },
        ]

        return self.llm.chat(messages).strip()