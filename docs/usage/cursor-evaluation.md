# Cursor harness evaluation

The [offline harness protocol](../benchmark/harness-evaluation.md) defines the 15-minute exploration budget, same-session answer-only follow-up, and tool admission criteria. Headless mode supports the follow-up and records each stage separately. The ACP transport remains available for attachment diagnostics.

The Cursor adapter uses the frozen public packet and the existing boxed scorer. ACP receives the originals as ordered PNG attachments. Headless mode presents the same images as ordered local files for the Cursor Read tool and records the CLI's terminal token counts. Each case starts a fresh session with an explicit model and a Bubblewrap filesystem containing the current case and the CLI. The answer key, source geometry, and scoring files stay in the parent process.

Use an installed Cursor CLI with account authorization and a model that accepts images. `agent models` lists the selectors enabled for that account. The collector checks the selected variant against the exact model ID or name reported by the session. Before running a new route, check that it reads two distinguishable images and completes a local image-processing command. [Cursor ACP](https://cursor.com/docs/cli/acp) · [Cursor Headless CLI](https://cursor.com/docs/cli/headless)

The agent can use Cursor's image and file tools and run `./compute` after writing `work/analysis.py`. The collector approves this one shell command. A separate Bubblewrap process runs the script with the original images, the working directory, and the preinstalled vision libraries. That process has a private network namespace, a clean environment, and no access to Cursor authentication or scoring inputs.

## Prepare and run a small cohort

Supply the board and frozen case artifacts described in the [board prerequisites](README.md#retained-benchmark-artifacts).

```bash
RUN=work_dirs/runs/cursor-pilot/grok-high-headless
BOARD=work_dirs/runs/final-200/board.json
AGENT_BIN="$(command -v agent)"

.venv/bin/python -m spatial_benchmark.evaluation.harness.cursor prepare "$BOARD" "$RUN" \
  --agent "$AGENT_BIN" --transport headless --model grok-4.7-high \
  --resolved-model "$CURSOR_PREFLIGHT_MODEL_NAME" --timeout 900 \
  --case 101 --case 128 --case 151
.venv/bin/python -m spatial_benchmark.evaluation.harness.cursor run "$RUN" --jobs 3
.venv/bin/python -m spatial_benchmark.evaluation.harness.cursor score "$RUN"
```

Set `CURSOR_PREFLIGHT_MODEL_NAME` to the exact name returned by the headless synthetic check for the requested selector. The run records the CLI version, model selector, timeout, frozen prompt and image hashes, CLI events, tool statuses, and stop reason. Repeating the run resumes slots without a terminal receipt. Failed or timed-out slots keep their receipt. If Cursor reports that the account reached its monthly usage limit, the evaluator saves that attempt and stops admitting cases. Use a separate run to deliberately retest failed slots. The scorer locks predictions before opening the proof receipts.

## Optional visual API

Start the resident VGGT and SAM 2 worker before opening evaluation slots. The command below shows a worker on a dedicated GPU with physical index 7. Wait for the ready message, then pass `--vision-worker work_dirs/vision-runtime/vision.sock` to `prepare`. The worker preloads both models, serializes inference on the chosen device, and can serve several evaluation runs. For a standalone diagnostic, `--vision-device cpu` uses the per-call subprocess path.

```bash
CUDA_VISIBLE_DEVICES=7 .venv/bin/python -m spatial_benchmark.evaluation.tools.vision_daemon \
  --device cuda --socket work_dirs/vision-runtime/vision.sock
```

The tested local setup pins VGGT source at `a288dd0f14786c93483e45524328726ab7b1b4ce` with the `860abec7937d` checkpoint and SAM 2 source at `2b90b9f5ceec907a1c18123530e92e794ad901a4` with `sam2.1_hiera_small.pt` (SHA-256 `6d1aa6f30de5c92224f8172114de081d104bbd23dd9dc5c58996f0cad5dc4d38`). Put the SAM 2 source in `work_dirs/vision-runtime/sam2` and the checkpoint in `assets/models/sam2.1-hiera-small/`. The host vision Python environment needs PyTorch, torchvision, safetensors, Hugging Face Hub, Hydra Core, and SAM 2 dependencies. Weights and dependencies are provisioned before starting a test. [SAM 2 installation](https://github.com/facebookresearch/sam2#installation)

```python
from vision_tools import sam2, vggt

geometry = vggt([1, 3])
masks = sam2(2, points=[[140, 95]], labels=[1])
```

VGGT returns `geometry.npz` with estimated world-to-camera matrices, grid intrinsics, depth, points, confidence, and original-image regions on the padded grid. Its scale is model-relative. SAM 2 returns full-resolution mask PNGs and candidate scores. Both return a case-relative `directory` for their output files. The runner writes tool receipts and outputs alongside the model receipt. A queued request with an expired exploration deadline is skipped. An inference already running at cutoff can finish on the resident worker and its result stays outside the answer-only turn.

Cursor cost is recorded in USD when the ACP stream reports a USD amount. Headless receipts include the token counts returned by the CLI when the turn completes. For account reconciliation, compare the model and UTC run window against Cursor's usage export. Keep any list-price estimate separate from quota consumption and dashboard charges. Missing usage does not count as zero. Use a separate output directory for each model and transport.

For initial throughput and cost checks, use the same small cohort across eligible Cursor models. Check availability with `agent models`, then verify multi-image and local tool support for the exact variant. The CLI selector and ACP model ID can differ. The runner checks both before accepting an answer. Record model variant, timeouts, request errors, costs, and tools alongside boxed accuracy.
