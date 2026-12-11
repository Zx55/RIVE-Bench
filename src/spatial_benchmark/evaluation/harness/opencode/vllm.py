"""Pinned local models available to the OpenCode harness."""

from pathlib import Path

from spatial_benchmark.evaluation.direct.vllm import CHECKPOINTS, CONTEXT, QWEN
from spatial_benchmark.evaluation.direct.vllm import settings as qwen_settings
from spatial_benchmark.evaluation.harness.session import Event

GEMMA = "gemma-4-31b-it"
GEMMA_REVISION = "842da3794eaa0b77d5f08bae87a17459d91ff475"
GEMMA_CHECKPOINT = "gca-gemma4-31b-it-842da379"
CONTEXTS = {QWEN: CONTEXT, GEMMA: 65536}
MODELS = {
    QWEN: ((CHECKPOINTS[1],),),
    GEMMA: (
        ("models--google--gemma-4-31B-it", "snapshots", GEMMA_REVISION),
        (GEMMA_CHECKPOINT,),
    ),
}


def checkpoint_matches(model: str, root: str) -> bool:
    parts = Path(root).parts
    return any(parts[-len(suffix) :] == suffix for suffix in MODELS[model])


def settings(model: str = QWEN) -> Event:
    if model == GEMMA:
        return {
            "model": model,
            "seed": 11,
            "temperature": 1.0,
            "top_p": 0.95,
            "top_k": 64,
            "chat_template_kwargs": {"enable_thinking": True},
        }
    return qwen_settings()


def provider(endpoint: str, model: str = QWEN) -> Event:
    body = settings(model)
    del body["model"]
    body["max_completion_tokens"] = None
    return {
        "package": "@opencode/ai/providers/openai-compatible",
        "env": ["BENCHMARK_VLLM_API_KEY"],
        "compatibility": {"reasoningField": "reasoning"},
        "settings": {"baseURL": endpoint, "apiKey": "local-only"},
        "body": body,
        "models": {
            model: {
                "capabilities": {
                    "tools": True,
                    "input": ["text", "image"],
                    "output": ["text"],
                    "reasoning": {"supported": True},
                    "temperature": True,
                },
                "limit": {"context": CONTEXTS[model], "output": CONTEXTS[model]},
            },
        },
    }
