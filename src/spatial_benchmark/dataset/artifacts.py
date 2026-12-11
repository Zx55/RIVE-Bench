"""Write JSON receipts and identify byte-exact artifacts."""

import hashlib
import json
from pathlib import Path
from typing import Any


def write_json(path: Path, record: Any) -> None:
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(record, indent=2) + "\n")
    temp.replace(path)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text())
