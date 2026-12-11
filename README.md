# RIVE-Bench

RIVE-Bench measures whether models can recover a task-relevant spatial state from indirect or distributed visual evidence and use it to make a separate geometric judgment. For example, a model may need to locate an occluded object from its reflection and shadow before deciding which sightline reaches it. The frozen release contains 200 questions and 994 original renders. A separate diagnostic provides 30 edited scenes with changed answers.

## Installation

From the repository root, use Python 3.11 or newer. The dependencies below cover the basic authoring and evaluation entry points.

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e . pillow numpy scipy opencv-python-headless httpx
python -m spatial_benchmark.dataset.build --help
python -m spatial_benchmark.evaluation.direct.runner --help
```

See the [usage guide](docs/usage/README.md) for Blender, Lean, and evaluation backends. The [documentation index](docs/README.md) links the architecture, authoring workflow, and experimental protocol.

## Load the frozen test split

Install the loader with `python -m pip install 'datasets>=4' pillow`. The [Hugging Face v1.1 release](https://huggingface.co/datasets/zx55/RIVE-Bench/tree/v1.1) has one test row per question and includes the original PNG bytes in display order.

```python
from datasets import load_dataset

test = load_dataset("zx55/RIVE-Bench", revision="v1.1", split="test", streaming=True)
item = next(iter(test))
print(item["id"], item["question"], item["options"], item["answer_format"])
for filename, image in zip(item["image_order"], item["images"], strict=True):
    print(filename, image.size)
```

Present the question, A–D options, answer format, and images in their released order. Keep answer keys, scene geometry, and proof materials outside the solver's inputs.

## Prepare an evaluation from Hugging Face

After installation, run these commands from the repository root to prepare question `001`. The adapter reads the v1.1 test split, preserves the original PNG bytes in order, and verifies the published item and Lean receipt hashes. This step needs no model endpoint.

```bash
python -m pip install 'datasets>=4'
python -m spatial_benchmark.evaluation.hf_v1_1 work_dirs/hf-v1.1-001 --case 001
python -m spatial_benchmark.evaluation.direct.runner prepare \
  work_dirs/hf-v1.1-001/board.json work_dirs/runs/hf-v1.1-001
```

Repeat `--case` to select several questions or omit it for all 200. To reuse downloaded v1.1 Parquet shards, pass `--parquet PATH` for each file containing the selected rows. For question `001`, pass `--parquet /path/to/test-00000-of-00004.parquet`. The adapter still reads the published manifests, answer key, and receipts from Hugging Face. [v1.1 Parquet shards](https://huggingface.co/datasets/zx55/RIVE-Bench/tree/v1.1/data)

The prepared run contains `inputs/001/item.json` and the eight released PNGs. The scoring receipt stays under the board's `private/` directory. Keep the board directory at its original path for scoring, and use new board and run directories for a fresh preparation. The same board works with the harness evaluators. [Evaluation commands and backend setup](docs/usage/README.md#run-the-direct-benchmark)

## Reproduction and scoring

- Rebuild the original and edited image packets from the frozen scene sources. [Render instructions](https://huggingface.co/datasets/zx55/RIVE-Bench/blob/v1.1/reproduction/rivebench-source/README.md#render-the-evaluation-packets)
- Replay the certificates with the pinned Lean toolchain. [Lean verification](https://huggingface.co/datasets/zx55/RIVE-Bench/blob/v1.1/reproduction/rivebench-source/README.md#replay-the-lean-certificates)
- Score each prediction by exact letter-set match. The item manifest records the ordered PNG hashes, and the results include per-question selections. [Answer key](https://huggingface.co/datasets/zx55/RIVE-Bench/blob/v1.1/answers.json) · [Item manifest](https://huggingface.co/datasets/zx55/RIVE-Bench/blob/v1.1/manifests/items.jsonl) · [Scoring protocol](https://huggingface.co/datasets/zx55/RIVE-Bench/blob/v1.1/reproduction/rivebench-source/README.md#evaluator-instructions-and-scoring) · [Evaluation records](https://huggingface.co/datasets/zx55/RIVE-Bench/tree/v1.1/results)
- Download the paired scenes and their separately verified labels for the answer-changing diagnostic. [Paired scenes](https://huggingface.co/datasets/zx55/RIVE-Bench/tree/v1.1/diagnostics/answer-change)

## License

This repository's software and documentation are available under the [MIT License](LICENSE).
