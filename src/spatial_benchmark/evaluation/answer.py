"""Parse a final boxed choice without reading the model's reasoning."""

import re
from collections.abc import Collection

PROTOCOL = "boxed-options-v1"
FINAL_BOX = re.compile(
    r"(?:\A|\n)[ \t]*(?P<open>\\\[|\\\(|\$\$|\$)?\s*"
    r"\\boxed\{\s*(?P<letters>[A-D](?:\s*,\s*[A-D])*)\s*\}"
    r"\s*(?P<close>\\\]|\\\)|\$\$|\$)?\Z"
)
CLOSE = {None: None, r"\[": r"\]", r"\(": r"\)", "$": "$", "$$": "$$"}


def parse_boxed(
    answer: str | None, options: Collection[str], *, multiple_select: bool
) -> str | None:
    match = FINAL_BOX.search((answer or "").strip())
    if match is None or CLOSE[match["open"]] != match["close"]:
        return None

    letters = [letter.strip() for letter in match["letters"].split(",")]
    selected = set(letters)
    if len(letters) != len(selected) or not selected.issubset(options):
        return None
    if not multiple_select and len(letters) != 1:
        return None
    return "".join(sorted(selected))
