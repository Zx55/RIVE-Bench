"""Pinned vision models offered by Volcengine Ark."""

from pathlib import Path

from spatial_benchmark.evaluation.harness.session import Event, RouteUnavailable

BASE_URL = "https://ark.cn-beijing.volces.com/api/v3"
PROVIDER = "benchmark-ark"
MODEL = "glm-5-3-flash-260828"
DEEPSEEK = "deepseek-v4-1-flash-261017"
KIMI = "kimi-k3-1-pro-261024"
DOUBAO = "doubao-seed-2-1-pro-260915"
MODEL_LIMITS = {
    MODEL: {"context": 1048576, "output": 131072},
    DEEPSEEK: {"context": 1048576, "output": 393216},
    KIMI: {"context": 1048576, "output": 1048576},
    DOUBAO: {"context": 1048576, "output": 262144},
}
CLIENT_KEY = "BENCHMARK_ARK_API_KEY"


def settings(model: str = MODEL) -> Event:
    if model == KIMI:
        return {"reasoning_effort": "high"}
    if model == DOUBAO:
        return {"thinking": {"type": "enabled"}, "reasoning": {"effort": "high"}}
    return {"thinking": {"type": "enabled"}, "reasoning_effort": "high"}


def load_api_key(path: Path) -> str:
    from dotenv import dotenv_values

    key = dotenv_values(path, interpolate=False).get("SEEDREAM_API_KEY")
    if not key:
        raise RouteUnavailable("SEEDREAM_API_KEY is missing from the Ark dotenv file.")
    return key


def provider(model: str = MODEL) -> Event:
    if model == DOUBAO:
        package = "@opencode/ai/providers/openai-compatible/responses"
        compatibility = {}
    else:
        package = "@opencode/ai/providers/openai-compatible"
        compatibility = {"reasoningField": "reasoning_content"}
    return {
        "package": package,
        "env": [CLIENT_KEY],
        "compatibility": compatibility,
        "settings": {"baseURL": BASE_URL, "apiKey": "{env:BENCHMARK_ARK_API_KEY}"},
        "body": settings(model),
        "models": {
            model: {
                "capabilities": {
                    "tools": True,
                    "input": ["text", "image"],
                    "output": ["text"],
                    "reasoning": {"supported": True},
                },
                "limit": MODEL_LIMITS[model],
            },
        },
    }
