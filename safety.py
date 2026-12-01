from llm import LLM
from utils import load_prompt, safe_json


class Safety:

    def __init__(self):

        self.llm = LLM()

    def check(self, message: str):

        prompt = load_prompt("safety")

        messages = [
            {
                "role": "system",
                "content": prompt,
            },
            {
                "role": "user",
                "content": message,
            },
        ]

        response = self.llm.chat(messages)

        return safe_json(response)