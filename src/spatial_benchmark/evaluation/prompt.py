"""Build the shared frozen question and ordered image prompts."""

import base64
import json
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import sha

FINAL = r"Put the single selected option letter in \boxed{LETTER} on the last line."
MULTIPLE = (
    r"Put all selected option letters, separated by commas, "
    r"in \boxed{LETTERS} on the last line."
)


def image_message(root: Path, record: dict[str, Any]) -> dict[str, Any]:
    path = root / record["path"]
    data = path.read_bytes()
    if sha(data) != record["sha256"]:
        raise ValueError(f"Input changed since freeze: {path}")
    return {
        "type": "image_url",
        "image_url": {
            "url": "data:image/png;base64," + base64.b64encode(data).decode()
        },
    }


def question_prompt(item: dict[str, Any]) -> str:
    options = "\n".join(
        f"{letter}. {label}" for letter, label in item["options"].items()
    )
    instruction = MULTIPLE if item.get("answer_format") == "multiple_select" else FINAL
    return f"{item['question']}\n\n{options}\n\n{instruction}"


def original_messages(root: Path, item: dict[str, Any]) -> list[dict[str, Any]]:
    """Number the released originals in their frozen order."""
    content = []
    for position, record in enumerate(item["images"], start=1):
        content.append({"type": "text", "text": f"Image {position}"})
        content.append(image_message(root, record))
    content.append({"type": "text", "text": question_prompt(item)})
    return [{"role": "user", "content": content}]


def frozen_messages(root: Path) -> list[dict[str, Any]]:
    item = json.loads((root / "item.json").read_text())
    return original_messages(root, item)
