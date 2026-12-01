import json
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent.parent


def load_prompt(name: str) -> str:
    """
    خواندن فایل Prompt از پوشه prompts
    """

    path = BASE_DIR / "prompts" / f"{name}.txt"

    if not path.exists():
        raise FileNotFoundError(path)

    return path.read_text(encoding="utf-8")


def safe_json(text: str) -> dict:
    """
    تبدیل متن به JSON
    """

    try:

        return json.loads(text)

    except json.JSONDecodeError:

        return {
            "success": False,
            "error": "Invalid JSON",
            "raw": text,
        }


def retry(func, attempts=3):

    last_exception = None

    for _ in range(attempts):

        try:

            return func()

        except Exception as e:

            last_exception = e

    raise last_exception


def read_text(path: str) -> str:

    return Path(path).read_text(
        encoding="utf-8"
    )


def write_text(
    path: str,
    content: str,
):

    Path(path).write_text(
        content,
        encoding="utf-8"
    )