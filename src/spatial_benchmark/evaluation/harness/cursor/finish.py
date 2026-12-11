"""Observe Cursor usage receipts and define the answer-only follow-up."""

import json
from pathlib import Path
from typing import Any


def trace(path: Path) -> dict[str, Any]:
    calls: set[str] = set()
    receipts = []
    session_id = None
    for line in path.read_text().splitlines() if path.exists() else ():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if call := event.get("model_call_id"):
            calls.add(call)
        if isinstance(event.get("usage"), dict):
            receipts.append({"type": event.get("type"), "usage": event["usage"]})
        if event.get("type") == "system" and event.get("subtype") == "init":
            session_id = event.get("session_id")
    return {
        "session_id": session_id,
        "observed_model_calls": len(calls),
        "provider_usage_receipts": receipts,
    }
