"""Direct no-tool requests to the Responses API."""

import json
import os
from collections.abc import Iterator
from pathlib import Path
from typing import Any
import httpx
from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.evaluation.prompt import original_messages

SOL = "gpt-5.6-sol"
RESPONSES_API = "https://api.openai.com/v1"
TIMEOUT = httpx.Timeout(3600, connect=15)


def settings() -> dict[str, Any]:
    return {
        "model": SOL,
        "reasoning": {"effort": "medium"},
        "store": False,
        "stream": True,
    }


def responses_credential() -> tuple[str, str]:
    oauth = os.environ.get("OPENAI_ACCESS_TOKEN")
    if oauth:
        return oauth, "chatgpt-plan"

    key = os.environ.get("OPENAI_API_KEY")
    if key:
        return key, "platform-api-key"

    raise ValueError(
        "Set OPENAI_ACCESS_TOKEN for authorized ChatGPT plan usage or "
        "OPENAI_API_KEY for Platform access."
    )


def preflight_sol(token: str) -> None:
    with httpx.Client(timeout=TIMEOUT) as client:
        reply = client.get(
            f"{RESPONSES_API}/models", headers={"Authorization": f"Bearer {token}"}
        )
        reply.raise_for_status()
        catalog = reply.json()
    models = catalog.get("models", catalog.get("data", ()))
    if not any(row.get("slug", row.get("id")) == SOL for row in models):
        raise ValueError(f"The authorized model catalog does not list {SOL}.")


def responses_input(messages: list[dict[str, Any]]) -> list[dict[str, Any]]:
    content = []
    for item in messages[0]["content"]:
        if item["type"] == "text":
            content.append({"type": "input_text", "text": item["text"]})
        else:
            content.append(
                {
                    "type": "input_image",
                    "image_url": item["image_url"]["url"],
                    "detail": "high",
                }
            )
    return [{"role": "user", "content": content}]


def events(lines: Iterator[str]) -> Iterator[dict[str, Any]]:
    data: list[str] = []
    for line in lines:
        if line.startswith("data:"):
            data.append(line.removeprefix("data:").lstrip())
        if not line and data:
            payload = "\n".join(data)
            data.clear()
            if payload != "[DONE]":
                yield json.loads(payload)


def terminal_response(reply: httpx.Response) -> dict[str, Any]:
    for event in events(reply.iter_lines()):
        match event["type"]:
            case "response.completed" | "response.incomplete" | "response.failed":
                return event["response"]
            case "error":
                code = event.get("code") or "stream_error"
                raise RuntimeError(f"Responses stream error ({code}).")
    raise RuntimeError("Responses stream closed before a terminal event.")


def read_responses(raw: dict[str, Any]) -> dict[str, Any]:
    output = raw.get("output", ())
    tools = [
        row["type"] for row in output if row["type"] not in {"message", "reasoning"}
    ]
    messages = [
        row for row in output if row["type"] == "message" and row["role"] == "assistant"
    ]
    answer = None
    if messages:
        answer = "\n".join(
            part["text"]
            for part in messages[-1]["content"]
            if part["type"] == "output_text"
        )
    return {
        "answer": answer,
        "finish_reason": raw["status"],
        "accepted": raw["status"] == "completed" and not tools,
        "tools": tools,
        "usage": raw.get("usage"),
        "response_id": raw.get("id"),
        "returned_model": raw.get("model"),
    }


def infer_sol(
    token: str, root: Path, item: dict[str, Any], out: Path
) -> dict[str, Any]:
    messages = original_messages(root, item)
    payload = settings() | {"input": responses_input(messages)}
    with httpx.Client(timeout=TIMEOUT) as client:
        with client.stream(
            "POST",
            f"{RESPONSES_API}/responses",
            headers={"Authorization": f"Bearer {token}"},
            json=payload,
        ) as reply:
            reply.raise_for_status()
            raw = terminal_response(reply)
    write_json(out / "response.json", raw)
    if raw["status"] == "failed":
        code = (raw.get("error") or {}).get("code") or "unknown_error"
        raise RuntimeError(f"Responses request failed ({code}).")
    return read_responses(raw)
