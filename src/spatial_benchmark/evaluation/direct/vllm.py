"""Direct requests to the local vLLM service."""

import time
from pathlib import Path
from typing import Any
import httpx
from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.evaluation.prompt import original_messages

MODELS = ("qwen3.5-9b", "qwen3.8-27b")
CHECKPOINTS = (
    "Qwen3.5-9B-c2022362",
    "Qwen3.8-27B-37561816",
)
CONTEXT = 32768
SAMPLING = {
    "temperature": 1.0,
    "top_p": 0.95,
    "top_k": 20,
    "min_p": 0.0,
    "presence_penalty": 1.5,
    "repetition_penalty": 1.0,
}
QWEN = MODELS[1]
TIMEOUT = httpx.Timeout(3600, connect=15)


def settings() -> dict[str, Any]:
    return {
        "model": QWEN,
        "seed": 11,
        "chat_template_kwargs": {"enable_thinking": True},
        **SAMPLING,
    }


def await_server(
    client: httpx.Client, url: str, model: str, checkpoint: str
) -> dict[str, Any]:
    deadline = time.monotonic() + 360
    while time.monotonic() < deadline:
        try:
            response = client.get(f"{url}/models", timeout=5)
            if response.is_success:
                metadata = response.json()["data"][0]
                if (
                    metadata["id"] != model
                    or metadata["max_model_len"] != CONTEXT
                    or Path(metadata["root"]).name != checkpoint
                ):
                    raise ValueError(f"Unexpected server at {url}: {metadata}")
                return metadata
        except httpx.RequestError:
            pass
        time.sleep(2)
    raise TimeoutError(f"{model} server did not become ready: {url}")


def preflight_qwen(url: str) -> None:
    with httpx.Client(timeout=TIMEOUT, trust_env=False) as client:
        await_server(client, url, QWEN, CHECKPOINTS[1])


def infer_qwen(
    endpoint: str, root: Path, item: dict[str, Any], out: Path
) -> dict[str, Any]:
    messages = original_messages(root, item)
    payload = settings() | {"messages": messages}
    with httpx.Client(timeout=TIMEOUT, trust_env=False) as client:
        reply = client.post(f"{endpoint}/chat/completions", json=payload)
        reply.raise_for_status()
        raw = reply.json()
    write_json(out / "response.json", raw)

    choice = raw["choices"][0]
    message = choice["message"]
    tools = message.get("tool_calls") or []
    return {
        "answer": message.get("content"),
        "finish_reason": choice["finish_reason"],
        "accepted": choice["finish_reason"] == "stop" and not tools,
        "tools": tools,
        "usage": raw["usage"],
        "response_id": raw.get("id"),
        "returned_model": raw.get("model"),
    }
