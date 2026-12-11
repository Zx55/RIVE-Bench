"""Compatibility imports for frozen prompts and vLLM settings."""

from spatial_benchmark.evaluation.direct.vllm import CHECKPOINTS as CHECKPOINTS
from spatial_benchmark.evaluation.direct.vllm import CONTEXT as CONTEXT
from spatial_benchmark.evaluation.direct.vllm import MODELS as MODELS
from spatial_benchmark.evaluation.direct.vllm import SAMPLING as SAMPLING
from spatial_benchmark.evaluation.direct.vllm import await_server as await_server
from spatial_benchmark.evaluation.prompt import frozen_messages as frozen_messages
from spatial_benchmark.evaluation.prompt import original_messages as original_messages
from spatial_benchmark.evaluation.prompt import question_prompt as question_prompt
