# Offline harness evaluation

The harness track measures which spatial questions agents can solve using the released observations, general-purpose code, and optional offline visual tools. The [evaluation protocol](evaluation.md) defines the common item, answer, and scoring contracts. Compare results for the same model, item, and settings when measuring the effect of a harness or a tool package.

The planned direct baselines are Qwen3.8-27B, Qwen3.5-9B, GPT-5.6 Sol Medium, and GPT-6.2 Sol Medium. The planned harness systems use Codex for the two Sol models, OpenCode for Qwen3.8-27B, and the verified Cursor routes below. Record each local tool package and model variant before running a comparison.

## Input and execution boundary

Freeze the release version, case IDs, question and option text, original RGB bytes and order, boxed instruction, model variant, and tool configuration. Use a fresh session and workspace for each case. The solver sees the question, four options, and all released originals in their frozen order, including supplementary views. Keep difficulty, view roles, source geometry, scene JSON, authoring code, Lean, labels, alternate worlds, and prior trajectories outside the solver workspace.

Agents may create and run code, inspect or transform the supplied images, and iterate on their own intermediate files. Execution uses a private network namespace and a read-only mount of the current case's originals. Disable search, browsing, web fetch, downloads, and external MCP tools. The model client retains the connection required for provider inference. Before admitting a route, demonstrate that case code can read its public inputs and cannot reach the network, authorization files, or the authoring checkout.

## Time and tool budget

Apply a 15-minute exploration limit per case, starting at admission to an execution slot. Include case setup, model requests, retries, Python execution, visual tool queues, and GPU inference. A three-minute VGGT call consumes three minutes of this budget. Report the benchmark dispatch queue separately. There is no fixed tool-call count. Use an answer that finishes within exploration. At the limit, stop the active turn and in-flight local work, then append a single answer-only message to the same conversation. The follow-up has no evaluator-imposed time limit. Record exploration, follow-up, and total elapsed time, along with the answer stage and session ID.

The code-only condition provides the pinned offline runtime, including Pillow, NumPy, and OpenCV. A Python tool call can return a PNG by naming a file in its work directory. An omitted or empty PNG name requests text only. The visual-tool condition adds optional VGGT for inferred camera parameters, depth, and point maps, and SAM 2 for masks prompted by points or boxes. The API accepts one-based original image IDs, writes results to its case-specific output directory, and records inputs, model settings, outcomes, and queue and execution time. The solver selects evidence and decides whether it supports its answer. [VGGT](https://github.com/facebookresearch/vggt) · [SAM 2](https://github.com/facebookresearch/sam2)

## Cursor admission and run stages

Pin Grok 4.7 High at standard speed, Kimi K3 High, DeepSeek V4.1 Flash 1017 High, and GLM 5.2 High when evaluating the corresponding Cursor systems. Verify both the account selector and variant reported by the live session. Identify the visual input path for each system. The GLM 5.2 Cursor route passed the synthetic image check through Cursor Read. Z.ai documents a text interface for GLM 5.2. Report Cursor's image-reading route as a system configuration and record any documented visual frontend. [Z.ai GLM-5.2](https://docs.z.ai/guides/llm/glm-5.2)

1. Check exact-variant inference on ordered synthetic images, isolated local code, and a terminal usage receipt. Use the production boxed parser on scored cases. Exercise the visual tool interfaces independently before entering the visual-tool condition.
2. Take the same two or three cases from the frozen 12-item cohort for each eligible route. Label a code-only run as a transport and completion check. Expand to the shared 12 only after the route is usable and its cost can be reconciled.
3. Preserve the complete attempt ledger before scaling to 300 items. Use the same public packets and tool package across compatible harnesses. Use matched cases within the same model to measure the contribution of VGGT and SAM 2.

## Codex, OpenCode, and DeepSeek Harness admission

Run the same checks on the exact model and provider route before starting scored cases. Codex pins the model and reasoning effort on the same thread for both turns. OpenCode switches the existing session to an agent with no tools for the final turn. DeepSeek Harness cancels the active ACP turn and closes tool access at the Responses relay before appending the follow-up to the same session. The evaluator closes Python and resident vision tool admission before each follow-up. For the GPT-5.6 Sol High harness comparison, freeze the same cases and tool service across all three arms. Record native Codex serving and the public Responses configuration so any difference can be interpreted at the system level. [Harness run commands](../usage/codex-opencode-evaluation.md)

## Receipts and reporting

Lock predictions before loading labels. Report exact-match accuracy over the intended scoring cohort, valid completion rate, timeout, format and provider failures, per-tier and per-mechanism outcomes, and scene-group counts. Preserve the distinction between an attempted failure, an unavailable route, and a case that was never dispatched. For paired arms, report recovered errors, regressions, the paired denominator, and uncertainty.

Report median and tail wall time, model round trips, tool calls, queue and execution time, and token counts where the provider supplies them. Preserve usage events for each stage. In the tested Cursor headless stream, an interrupted exploration can have observed model round trips and no token receipt. Mark those token counts unavailable. Keep equivalent list pricing separate from account quota and billed charges. Reconcile the recorded window with Cursor Usage and include consumption from unsuccessful attempts. Retain model and tool receipts under `work_dirs/`. [Cursor run commands](../usage/cursor-evaluation.md)
