# Codex, OpenCode, and DeepSeek Harness evaluation

These backends use the [offline harness protocol](../benchmark/harness-evaluation.md) and the frozen public packets. Each case gets a fresh session, the ordered PNG originals, a private work directory, and the same boxed scorer. The evaluator admits only the offline Python tool during exploration. It can write files, use the installed image-processing libraries, and return a generated PNG to the conversation. An optional resident vision worker adds VGGT and SAM 2 through the same API as Cursor. The case Python runs in Bubblewrap with a private network namespace, read-only originals, and no provider credentials or authoring and scoring files.

Supply the board and frozen case artifacts described in the [board prerequisites](README.md#retained-benchmark-artifacts).

## Codex with a ChatGPT subscription

The runner starts its own Codex App Server and uses the existing ChatGPT CLI file login. Choose `gpt-5.6-sol` or `gpt-6.2-sol` with `--codex-model`. The default `--codex-effort` is `high`. Use `--codex-effort medium` to reproduce the historical Medium condition. Each fresh thread checks the pinned model and reasoning effort. The runner disables model fallback and uses an evaluator-specific permission profile. On timeout it interrupts the active turn and waits for the terminal event before asking for a boxed answer on the same thread. App Server registers the Python tool for the lifetime of a thread. The evaluator closes its execution gate before the follow-up, so attempted calls cannot run or retrieve a tool result.

The three IDs below illustrate a pilot batch. Freeze the actual cohort once and pass the approved pilot IDs to `run --case` before opening the remaining slots.

```bash
BOARD=work_dirs/runs/final-200/board.json
RUN=work_dirs/runs/harness/codex-sol56
CODEX_BIN="$(command -v codex)"

.venv/bin/python -m spatial_benchmark.evaluation.harness prepare "$BOARD" "$RUN" \
  --backend codex --agent "$CODEX_BIN" --codex-model gpt-5.6-sol --codex-effort high \
  --case 1 --case 2 --case 3
.venv/bin/python -m spatial_benchmark.evaluation.harness run "$RUN" --jobs 3 \
  --case 1 --case 2 --case 3
.venv/bin/python -m spatial_benchmark.evaluation.harness score "$RUN"
```

The quota ledger records the included-usage windows before admission, after three completions and every twelve thereafter, and on shutdown. The default reserve is 50% remaining for each ordinary usage window. The runner stops admitting new cases when it detects the reserve or a provider authorization or quota error. Already-active cases can still consume quota between snapshots. Use a small first batch to measure the draw before increasing concurrency. Account window changes can include other activity. Report them separately from token counts and any billed credits. [Codex App Server](https://learn.chatgpt.com/docs/app-server) · [Codex usage and pricing](https://learn.chatgpt.com/docs/pricing#included-usage)

## OpenCode with local vLLM

Use OpenCode v2.4.3 and one loopback vLLM endpoint per replica. For the default Qwen route, each endpoint must serve `qwen3.8-27b` from `Qwen3.8-27B-37561816` with a 32,768-token context, thinking, and automatic tool choice. For the repository's vLLM 0.18 installation and checkpoint template, the expected parser settings are `--reasoning-parser qwen3 --enable-auto-tool-choice --tool-call-parser qwen3_xml`. Validate the parser and multi-image limit with a synthetic tool call before admitting benchmark cases. The synthetic check should also force a timeout and verify that the new answer uses the same session with no tool definitions in the request.

The default route uses the repository's direct Qwen sampling settings. OpenCode passes the original images with attachment resizing disabled. vLLM determines the available generation length from its own tokenized request. A server instance shares at most two concurrent case sessions on its replica and keeps each session on that replica. With six replicas, `--jobs 12` fills the twelve case slots. The second arm can run independently of Codex quota.

```bash
BOARD=work_dirs/runs/final-200/board.json
RUN=work_dirs/runs/harness/opencode-qwen38
OPENCODE_BIN=/absolute/path/to/opencode-v2.4.3

.venv/bin/python -m spatial_benchmark.evaluation.harness prepare "$BOARD" "$RUN" \
  --backend opencode --agent "$OPENCODE_BIN" --case 1 --case 2 --case 3 \
  --vllm-endpoint http://127.0.0.1:8100/v1 --vllm-endpoint http://127.0.0.1:8101/v1
.venv/bin/python -m spatial_benchmark.evaluation.harness run "$RUN" --jobs 3
.venv/bin/python -m spatial_benchmark.evaluation.harness score "$RUN"
```

Repeat `--vllm-endpoint` for more replicas. To use the same warmed VGGT and SAM 2 service across both arms, [start one resident worker](cursor-evaluation.md#optional-visual-api) and add the same `--vision-worker` socket to both `prepare` commands. [OpenCode Server API](https://opencode.ai/docs/api) · [vLLM tool calling](https://docs.vllm.ai/en/latest/features/tool_calling/)

For Gemma 4 31B IT, prepare with `--vllm-model gemma-4-31b-it` and point to replicas serving the pinned BF16 checkpoint at revision `842da3794eaa0b77d5f08bae87a17459d91ff475`. Download the revision to the shared Hugging Face Hub cache and pass its snapshot directory to vLLM. The pilot also accepts the existing local alias `gca-gemma4-31b-it-842da379`. Use a Gemma 4-capable vLLM build with the `gemma4` reasoning and tool parsers, auto tool choice, and a 65,536-token context. The runner enables thinking with temperature 1.0, top-p 0.95, and top-k 64. It disables OpenCode automatic compaction for this route so the initial request and later turns retain the original images. vLLM enforces the context limit. Record the 32,768-token pilot separately because two tool histories exceeded its context before the wall-clock deadline. With three TP2 replicas, `run --jobs 3` gives one active question per replica. [Gemma 4 vLLM guide](https://docs.vllm.ai/projects/recipes/en/latest/Google/Gemma4.html)

## OpenCode with Volcengine Ark

Use `--backend opencode --opencode-ark` to pin `glm-5-3-flash-260828` with thinking enabled and high reasoning effort on the Beijing Ark endpoint. The runner uses `python-dotenv` to load `SEEDREAM_API_KEY` from the repository's `.env` at run time and passes it only to the OpenCode server. Omit `--vllm-endpoint`. The same OpenCode session, tool isolation, boxed scoring, and answer-only continuation apply. A single OpenCode server shares the requested concurrent case slots against Ark.

Add `--ark-model deepseek-v4-1-flash-261017` to `prepare` for DeepSeek V4.1 Flash 1017 High on the standard endpoint. The model ID, reasoning effort, and original image attachments are pinned in the frozen run. For standard DeepSeek online inference, use the Ark peak or off-peak rate in effect when each request finishes. [Ark pricing](https://console.volcengine.com/ark/region:cn-beijing/docs/model-pricing)

Use `--ark-model doubao-seed-2-1-pro-260915` for Seed 2.1 Pro High. Its route uses the native OpenCode Responses adapter to retain Ark's encrypted reasoning items across tool calls. [Ark reasoning context](https://console.volcengine.com/ark/region:cn-beijing/docs/responses-api-deep-thinking)

```bash
BOARD=work_dirs/runs/final-200/board.json
RUN=work_dirs/runs/harness/opencode-ark-glm53
OPENCODE_BIN=/absolute/path/to/opencode-v2.4.3

.venv/bin/python -m spatial_benchmark.evaluation.harness prepare "$BOARD" "$RUN" \
  --backend opencode --opencode-ark --agent "$OPENCODE_BIN" --case 1 --case 2 --case 3 \
  --vision-worker work_dirs/vision-runtime/deepseek300.sock
.venv/bin/python -m spatial_benchmark.evaluation.harness run "$RUN" --jobs 3
.venv/bin/python -m spatial_benchmark.evaluation.harness score "$RUN"
```

Keep OpenCode's per-call usage for both stages. Compare estimated fees from reported uncached input, cache hits, and output including reasoning against the Ark bill for the same window. Missing usage on an interrupted request leaves the receipt-based estimate incomplete. [Ark pricing](https://console.volcengine.com/ark/region:cn-beijing/docs/model-pricing)

## Same-model harness comparison

Use the native ChatGPT login for Codex and Sign in with ChatGPT for the public Responses route shared by OpenCode and DeepSeek Harness. Run the sign-in module in the evaluation environment with `httpx` and `PyJWT[crypto]` installed. Complete the consent flow in a browser that can reach the loopback callback. For a remote evaluation host, forward local port 17855 to port 17855 on that host before opening the sign-in URL. The evaluator retains the credential in its private configuration directory. The harness processes receive a local relay credential. The subscription route requires `gpt-5.6-sol` in the authorized model catalog. [Sign in with ChatGPT](https://developers.openai.com/siwc/token-sharing-open-source/sign-in) · [Model discovery and inference](https://developers.openai.com/siwc/token-sharing-open-source/models-and-inference)

```bash
.venv/bin/python -m spatial_benchmark.evaluation.harness.responses.auth --port 17855
```

Pass the same board, case IDs, and vision worker socket to all three `prepare` commands. Use `--backend codex --codex-model gpt-5.6-sol --codex-effort high` for the native Codex arm, `--backend opencode --opencode-sol` with OpenCode 2.4.3 for the second arm, and `--backend deepseek` with the DeepSeek Harness 0.2.3-alpha.3 standalone runtime executable for the third arm. The two Responses adapters pin the exact model and high reasoning effort in each request. DeepSeek Harness uses ACP for image inputs, tool callbacks, cancellation, and same-session continuation. Compare final outcomes at the paired case level and keep client-reported usage separate from subscription quota changes. Native Codex serving and the public Responses route may use distinct server-side defaults and model instructions.

DeepSeek Harness 0.2.3-alpha.3 can reject a large inline PNG during ACP admission. The adapter passes a pixel-verified lossless WebP to ACP when the original exceeds 3 MiB. The Python workspace continues to hold the frozen originals. DeepSeek Harness applies its native image encoding and budgets before the Responses request. Treat that preprocessing as part of the harness configuration. [ACP image issue](https://github.com/deepseek-ai/deepseek-harness/discussions/7196) · [DeepSeek Harness image budgets](https://github.com/deepseek-ai/deepseek-harness/blob/master/packages/llm/llm-pi-ai/README.md)

## Resume and inspect

Use the same run directory to resume cases without terminal receipts. Run a new directory for an intentional retest. The runner saves the frozen request, session identifiers, primary and follow-up durations, tool receipts, provider usage where available, and boxed predictions under each run directory. Dispatch waiting is separate from the 15-minute exploration window. Timeout recovery closes the tool gate before sending the same-session follow-up. The scorer locks predictions before reading the scoring receipts.
