"""Freeze, dispatch, and score harness runs."""

import argparse
import asyncio
import fcntl
import json
import math
import shutil
import subprocess
import time
from contextlib import AsyncExitStack
from dataclasses import asdict
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.evaluation.answer import PROTOCOL, parse_boxed
from spatial_benchmark.evaluation.direct.vllm import QWEN
from spatial_benchmark.evaluation.harness.codex import backend as codex
from spatial_benchmark.evaluation.harness.codex.quota import Quota
from spatial_benchmark.evaluation.harness.deepseek import backend as deepseek
from spatial_benchmark.evaluation.harness.opencode import ark, vllm
from spatial_benchmark.evaluation.harness.opencode import backend as opencode
from spatial_benchmark.evaluation.harness.protocol import FINAL_PROMPT, VISION_PROMPT
from spatial_benchmark.evaluation.harness.responses import relay
from spatial_benchmark.evaluation.harness.scoring import score
from spatial_benchmark.evaluation.harness.session import (
    Event,
    HarnessError,
    RouteUnavailable,
    explore,
    finalize,
)
from spatial_benchmark.evaluation.harness.tools import TOOL_PROMPT, PythonTool
from spatial_benchmark.evaluation.packets import case_input, freeze_case
from spatial_benchmark.evaluation.tools import vision_service
from spatial_benchmark.paths import REPOSITORY_ROOT

Provider = codex.AppServer | opencode.Server | deepseek.Provider


def version(agent: Path) -> str:
    return subprocess.check_output(
        [str(agent), "--version"], text=True, timeout=15
    ).strip()


def prepare(
    board: Path,
    output: Path,
    agent: Path,
    backend: str,
    cases: list[int],
    timeout: float,
    endpoints: list[str],
    vision: dict[str, str] | None,
    quota_floor: float,
    *,
    codex_model: str = codex.MODEL,
    codex_effort: str = codex.EFFORT,
    opencode_ark: bool = False,
    opencode_sol: bool = False,
    ark_model: str = ark.MODEL,
    vllm_model: str = QWEN,
) -> None:
    original = board.read_bytes()
    rows = [row for row in json.loads(original)["cases"] if row["number"] in cases]
    if (
        not rows
        or len(cases) != len(rows)
        or set(cases) != {row["number"] for row in rows}
    ):
        raise ValueError(
            "Supply a nonempty, unique list of case numbers from the board."
        )
    agent_version = version(agent)
    if backend == "opencode" and agent_version != f"opencode v{opencode.VERSION}":
        raise ValueError(f"OpenCode v{opencode.VERSION} is required.")
    if backend == "deepseek" and agent_version != deepseek.VERSION:
        raise ValueError(f"DeepSeek Harness {deepseek.VERSION} is required.")

    if opencode_ark and (backend != "opencode" or endpoints):
        raise ValueError("The Ark route requires OpenCode without vLLM endpoints.")
    if opencode_sol and (backend != "opencode" or endpoints or opencode_ark):
        raise ValueError(
            "The subscription route requires OpenCode without other routes."
        )
    if opencode_ark and ark_model not in ark.MODEL_LIMITS:
        raise ValueError("Unsupported Ark model.")
    if endpoints and vllm_model not in vllm.MODELS:
        raise ValueError("Unsupported local vLLM model.")
    if backend == "codex":
        model, model_settings = codex_model, {"effort": codex_effort}
    elif opencode_ark:
        model, model_settings = ark_model, ark.settings(ark_model)
    elif opencode_sol or backend == "deepseek":
        model, model_settings = relay.MODEL, relay.SETTINGS
    else:
        model, model_settings = vllm_model, vllm.settings(vllm_model)
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        stage = Path(temporary) / "run"
        frozen = [
            freeze_case(row, stage / "inputs" / f"{row['number']:03}") for row in rows
        ]
        write_json(
            stage / "run.json",
            {
                "provider": backend,
                "protocol": PROTOCOL,
                "model": model,
                "resolved_model": model,
                "agent": str(agent),
                "agent_version": agent_version,
                "timeout_seconds": timeout,
                "board_sha256": sha(original),
                "cases": frozen,
                "vision_assets": vision,
                "vllm_endpoints": endpoints,
                "quota_floor_remaining_percent": quota_floor
                if backend == "codex"
                else None,
                "model_settings": model_settings,
                "tool_prompt_sha256": sha(
                    (TOOL_PROMPT + (VISION_PROMPT if vision else "")).encode()
                ),
                "followup_prompt_sha256": sha(FINAL_PROMPT.encode()),
            }
            | ({"opencode_route": "ark"} if opencode_ark else {})
            | ({"opencode_route": "chatgpt-responses"} if opencode_sol else {})
            | (
                {
                    "opencode_auto_compaction": False,
                    "vllm_context_tokens": vllm.CONTEXTS[model],
                }
                if model == vllm.GEMMA
                else {}
            ),
        )
        stage.rename(output)


def copy_images(root: Path, item: Event, workspace: Path) -> list[Path]:
    originals = workspace / "images"
    originals.mkdir(parents=True)
    images = []
    for number, record in enumerate(item["images"], start=1):
        pixels = (root / record["path"]).read_bytes()
        if sha(pixels) != record["sha256"]:
            raise ValueError(f"Frozen image changed at position {number}.")
        path = originals / f"{number:02}.png"
        path.write_bytes(pixels)
        images.append(path)
    return images


async def attempt(
    output: Path,
    config: Event,
    row: Event,
    provider: Provider,
    sandbox: str,
    scratch: Path,
    vision_gate: asyncio.Semaphore,
    queued: float,
) -> None:
    started = time.monotonic()
    started_utc = datetime.now(UTC).isoformat()
    deadline = asyncio.get_running_loop().time() + config["timeout_seconds"]
    number = f"{row['number']:03}"
    receipts = output / "responses" / number
    receipts.mkdir(parents=True, exist_ok=True)
    root, item, question = case_input(output, row)
    assets = config["vision_assets"]
    endpoint_name = {
        "ark": "ark_endpoint",
        "chatgpt-responses": "responses_endpoint",
    }.get(config.get("opencode_route"), "vllm_endpoint")
    write_json(
        receipts / "request.json",
        {
            "provider": config["provider"],
            "model": config["model"],
            "protocol": config["protocol"],
            "model_settings": config["model_settings"],
            "manifest_sha256": row["manifest_sha256"],
            "prompt_sha256": row["prompt_sha256"],
            "images": [record["sha256"] for record in item["images"]],
            "exploration_seconds": config["timeout_seconds"],
            "vision_enabled": bool(assets),
            endpoint_name: provider.endpoint
            if isinstance(provider, opencode.Server)
            else None,
        },
    )

    result: Event = {
        "answer": None,
        "prediction": None,
        "status": "request_error",
        "reported_usd": None,
    }
    followup_started = None
    pause = None
    with TemporaryDirectory(prefix=f"c{number}-", dir=scratch) as temporary:
        runtime = Path(temporary)
        workspace = runtime / "workspace"
        images = copy_images(root, item, workspace)
        prompt = "\n\n".join(
            filter(None, (VISION_PROMPT if assets else "", TOOL_PROMPT, question))
        )
        tool = PythonTool(sandbox, workspace, runtime, receipts, deadline)
        try:
            async with AsyncExitStack() as stack:
                vision = AsyncExitStack()
                await stack.enter_async_context(vision)
                stack.push_async_callback(tool.close)
                async with asyncio.timeout_at(deadline):
                    if assets:
                        tool.vision = await vision.enter_async_context(
                            vision_service.serve(
                                workspace / "images",
                                runtime,
                                receipts,
                                assets,
                                vision_gate,
                                deadline,
                            )
                        )
                    if isinstance(provider, codex.AppServer):
                        context = codex.session(
                            provider,
                            workspace,
                            tool,
                            receipts,
                            model=config["model"],
                            effort=config["model_settings"]["effort"],
                        )
                    elif isinstance(provider, opencode.Server):
                        context = opencode.session(provider, workspace, tool, receipts)
                    else:
                        context = deepseek.session(provider, workspace, tool, receipts)
                    session = await stack.enter_async_context(context)

                result["session_id"] = session.id
                turn, interrupted = await explore(session, prompt, images, deadline)
                if interrupted is not None:
                    await tool.close()
                    await vision.aclose()
                    followup_started = time.monotonic()
                    result["answer_stage"] = "fallback"
                    (receipts / "fallback-prompt.txt").write_text(FINAL_PROMPT)
                    primary, turn = await finalize(session, interrupted)
                    result["primary"] = asdict(primary)

                assert turn is not None
                prediction = None
                if turn.status == "completed":
                    prediction = parse_boxed(
                        turn.answer,
                        item["options"],
                        multiple_select=item.get("answer_format") == "multiple_select",
                    )
                result.update(
                    answer=turn.answer,
                    prediction=prediction,
                    usage=turn.usage,
                    stop_reason=turn.status,
                    error=turn.error,
                    status=(
                        "parsed"
                        if prediction
                        else "format_error"
                        if turn.status == "completed"
                        else "request_error"
                        if turn.status == "failed"
                        else "incomplete"
                    ),
                )
        except RouteUnavailable as error:
            pause = error
            result.update(status="route_unavailable", error=str(error))
        except (HarnessError, TimeoutError, OSError) as error:
            result.update(
                status="timeout"
                if isinstance(error, TimeoutError)
                else "request_error",
                error=str(error) or type(error).__name__,
            )

    elapsed = time.monotonic() - started
    result.update(
        case_id=row["case_id"],
        manifest_sha256=row["manifest_sha256"],
        model=config["model"],
        started_utc=started_utc,
        finished_utc=datetime.now(UTC).isoformat(),
        seconds=round(elapsed, 3),
        dispatch_queue_seconds=round(started - queued, 3),
        exploration_seconds=round((followup_started or started + elapsed) - started, 3),
        followup_seconds=round(time.monotonic() - followup_started, 3)
        if followup_started is not None
        else None,
    )
    write_json(receipts / "result.json", result)
    print(f"{number} {result['prediction'] or result['status']}", flush=True)
    if pause:
        raise pause


async def dispatch(
    output: Path,
    config: Event,
    rows: list[Event],
    jobs: int,
    sandbox: str,
    scratch: Path,
    providers: list[Provider],
    quota: Quota | None,
) -> None:
    # Spread admissions across replicas before opening a second slot per replica.
    available: asyncio.Queue[Provider] = asyncio.Queue()
    remote = (
        quota is not None
        or config["provider"] == "deepseek"
        or config.get("opencode_route") in {"ark", "chatgpt-responses"}
    )
    slots = jobs if remote else min(2, math.ceil(jobs / len(providers)))
    for _ in range(slots):
        for provider in providers:
            available.put_nowait(provider)
    pending = iter(rows)
    vision_gate = asyncio.Semaphore(1)
    queued = time.monotonic()
    failures: list[RouteUnavailable] = []

    async def worker() -> None:
        while not failures:
            provider = await available.get()
            try:
                if failures:
                    return
                if quota:
                    quota.check()
                row = next(pending, None)
                if row is None:
                    return
                await attempt(
                    output, config, row, provider, sandbox, scratch, vision_gate, queued
                )
                if quota:
                    await quota.completed()
            except RouteUnavailable as error:
                failures.append(error)
            finally:
                available.put_nowait(provider)

    async with asyncio.TaskGroup() as group:
        for _ in range(min(jobs, available.qsize(), len(rows))):
            group.create_task(worker())
    if failures:
        raise failures[0]


async def run(output: Path, jobs: int, selected: list[int]) -> None:
    config = read_json(output / "run.json")
    agent = Path(config["agent"])
    if version(agent) != config["agent_version"]:
        raise ValueError("The installed CLI version differs from the frozen run.")
    rows = [row for row in config["cases"] if not selected or row["number"] in selected]
    if not rows or (selected and {row["number"] for row in rows} != set(selected)):
        raise ValueError("The requested cases must belong to this frozen run.")
    subscription = (
        config["provider"] == "deepseek"
        or config.get("opencode_route") == "chatgpt-responses"
    )
    if subscription:
        if (
            config["model"] != relay.MODEL
            or config["model_settings"] != relay.SETTINGS
            or config["vllm_endpoints"]
        ):
            raise ValueError(
                "Generation settings differ from the frozen subscription run."
            )
    elif config["provider"] == "codex":
        effort = config["model_settings"].get("effort")
        if config["model"] not in codex.MODELS or (
            effort not in codex.EFFORTS
            or config["model_settings"] != {"effort": effort}
        ):
            raise ValueError("Unsupported frozen Codex model or reasoning effort.")
    elif config["provider"] == "opencode":
        if config.get("opencode_route") == "ark":
            if (
                config["model"] not in ark.MODEL_LIMITS
                or config["model_settings"] != ark.settings(config["model"])
                or config["vllm_endpoints"]
            ):
                raise ValueError("Generation settings differ from the frozen Ark run.")
        elif config["model"] not in vllm.MODELS or config[
            "model_settings"
        ] != vllm.settings(config["model"]):
            raise ValueError("Generation settings differ from the frozen run.")
        elif config["model"] == vllm.GEMMA and (
            config.get("opencode_auto_compaction") is not False
            or config.get("vllm_context_tokens") != vllm.CONTEXTS[vllm.GEMMA]
        ):
            raise ValueError(
                "The Gemma run must freeze its context and compaction policy."
            )
    assets = config.get("vision_assets") or {}
    if config["tool_prompt_sha256"] != sha(
        (TOOL_PROMPT + (VISION_PROMPT if assets else "")).encode()
    ) or (config["followup_prompt_sha256"] != sha(FINAL_PROMPT.encode())):
        raise ValueError("Harness instructions differ from the frozen run.")
    sandbox = shutil.which("bwrap")
    if not sandbox:
        raise RouteUnavailable("Bubblewrap is required for offline evaluation tools.")

    with (
        (output / "harness.lock").open("w") as lock,
        TemporaryDirectory(prefix="spatial-h-") as work,
    ):
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        pending = [
            row
            for row in rows
            if not (
                output / "responses" / f"{row['number']:03}" / "result.json"
            ).exists()
        ]
        if not pending:
            return
        if socket := assets.get("worker_socket"):
            if await vision_service.resident_assets(Path(socket)) != assets:
                raise ValueError(
                    "The resident vision worker differs from the frozen run."
                )
        async with AsyncExitStack() as stack:
            scratch = Path(work)
            quota = None
            if subscription:
                plan = relay.Plan()
                await asyncio.to_thread(plan.check)
            if config["provider"] == "codex":
                server = await stack.enter_async_context(
                    codex.connect(agent, scratch, output)
                )
                quota = Quota(server, output, config["quota_floor_remaining_percent"])
                await quota.record("before")
                quota.check()
                async with asyncio.timeout(20):
                    await codex.require_model(server, config["model"], effort)
                providers: list[Provider] = [server]
            elif config["provider"] == "opencode":
                ark_key = None
                plan_relay = None
                if config.get("opencode_route") == "ark":
                    endpoints = [ark.BASE_URL]
                    ark_key = ark.load_api_key(REPOSITORY_ROOT / ".env")
                elif subscription:
                    plan_relay = await stack.enter_async_context(relay.serve(plan))
                    endpoints = [plan_relay.address]
                else:
                    endpoints = config["vllm_endpoints"]
                    metadata = await asyncio.gather(
                        *(
                            opencode.check_vllm(url, config["model"])
                            for url in endpoints
                        )
                    )
                    write_json(
                        output / "vllm-replicas.json",
                        dict(zip(endpoints, metadata, strict=True)),
                    )
                providers = [
                    await stack.enter_async_context(
                        opencode.connect(
                            agent,
                            url,
                            scratch / f"oc{i}",
                            output,
                            config["timeout_seconds"],
                            ark_api_key=ark_key,
                            ark_model=config["model"] if ark_key else ark.MODEL,
                            vllm_model=QWEN if ark_key else config["model"],
                            plan_relay=plan_relay,
                        )
                    )
                    for i, url in enumerate(endpoints)
                ]
            elif config["provider"] == "deepseek":
                providers = [deepseek.Provider(agent, plan)]
            else:
                raise ValueError(f"Unsupported harness: {config['provider']}.")
            try:
                await dispatch(
                    output, config, pending, jobs, sandbox, scratch, providers, quota
                )
            finally:
                if quota:
                    await quota.record("after")
                if config.get("opencode_route") == "chatgpt-responses" and plan_relay:
                    write_json(output / "responses-usage.json", plan_relay.events)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    freeze = sub.add_parser("prepare")
    freeze.add_argument("board", type=Path)
    freeze.add_argument("output", type=Path)
    freeze.add_argument(
        "--backend", choices=("codex", "opencode", "deepseek"), required=True
    )
    freeze.add_argument("--agent", type=Path, required=True)
    freeze.add_argument("--case", action="append", type=int, required=True)
    freeze.add_argument("--timeout", type=float, default=900)
    freeze.add_argument("--vllm-endpoint", action="append", default=[])
    freeze.add_argument("--vllm-model", choices=vllm.MODELS)
    routes = freeze.add_mutually_exclusive_group()
    routes.add_argument("--opencode-ark", action="store_true")
    routes.add_argument("--opencode-sol", action="store_true")
    freeze.add_argument("--ark-model", choices=ark.MODEL_LIMITS)
    freeze.add_argument("--vision-worker", type=Path)
    freeze.add_argument("--quota-floor", type=float, default=50)
    freeze.add_argument("--codex-model", choices=codex.MODELS)
    freeze.add_argument("--codex-effort", choices=codex.EFFORTS)
    execute = sub.add_parser("run")
    execute.add_argument("output", type=Path)
    execute.add_argument("--jobs", type=int, default=12)
    execute.add_argument("--case", action="append", type=int, default=[])
    sub.add_parser("score").add_argument("output", type=Path)
    args = parser.parse_args()
    output = args.output.resolve()

    try:
        if args.command == "prepare":
            if args.timeout <= 0 or not math.isfinite(args.timeout):
                parser.error("--timeout must be finite and positive.")
            if not 0 <= args.quota_floor < 100:
                parser.error("--quota-floor must be in [0, 100).")
            endpoints = [opencode.local_endpoint(url) for url in args.vllm_endpoint]
            if args.opencode_ark and args.backend != "opencode":
                parser.error("--opencode-ark requires the OpenCode backend.")
            if args.opencode_sol and args.backend != "opencode":
                parser.error("--opencode-sol requires the OpenCode backend.")
            if args.ark_model and not args.opencode_ark:
                parser.error("--ark-model requires --opencode-ark.")
            if args.vllm_model and not endpoints:
                parser.error("--vllm-model requires --vllm-endpoint.")
            local_route = args.backend == "opencode" and not (
                args.opencode_ark or args.opencode_sol
            )
            if local_route != bool(endpoints) or len(set(endpoints)) != len(endpoints):
                parser.error("Supply distinct --vllm-endpoint flags only for OpenCode.")
            if args.backend != "codex" and (args.codex_model or args.codex_effort):
                parser.error(
                    "--codex-model and --codex-effort require the Codex backend."
                )
            assets = (
                asyncio.run(vision_service.resident_assets(args.vision_worker))
                if args.vision_worker
                else None
            )
            prepare(
                args.board,
                output,
                args.agent.absolute(),
                args.backend,
                args.case,
                args.timeout,
                endpoints,
                assets,
                args.quota_floor,
                codex_model=args.codex_model or codex.MODEL,
                codex_effort=args.codex_effort or codex.EFFORT,
                opencode_ark=args.opencode_ark,
                opencode_sol=args.opencode_sol,
                ark_model=args.ark_model or ark.MODEL,
                vllm_model=args.vllm_model or QWEN,
            )
        elif args.command == "run":
            if args.jobs < 1:
                parser.error("--jobs must be positive.")
            asyncio.run(run(output, args.jobs, args.case))
        else:
            score(output)
    except (ValueError, OSError, HarnessError) as exc:
        parser.exit(1, f"Harness evaluation: {exc}\n")
