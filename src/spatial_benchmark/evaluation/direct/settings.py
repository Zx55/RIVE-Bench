"""Resolve the frozen model settings for a direct condition."""

from typing import Any

from spatial_benchmark.evaluation.direct import responses, vllm


def model_settings(condition: str) -> dict[str, Any]:
    return vllm.settings() if condition == "qwen" else responses.settings()
