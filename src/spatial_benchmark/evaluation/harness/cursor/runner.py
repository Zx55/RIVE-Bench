"""Freeze, run, and score a Cursor Agent evaluation via the ACP CLI."""

import argparse
import asyncio
import base64
import fcntl
import json
import os
import shutil
import subprocess
import time
from contextlib import AsyncExitStack
from datetime import UTC, datetime
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.evaluation.answer import PROTOCOL, parse_boxed
from spatial_benchmark.evaluation.harness.cursor.acp import CursorError, evaluate
from spatial_benchmark.evaluation.harness.cursor.compute import serve
from spatial_benchmark.evaluation.harness.cursor.finish import trace
from spatial_benchmark.evaluation.harness.cursor.headless import (
    evaluate as evaluate_headless,
)
from spatial_benchmark.evaluation.harness.protocol import FINAL_PROMPT, VISION_PROMPT
from spatial_benchmark.evaluation.harness.scoring import score
from spatial_benchmark.evaluation.packets import case_input, freeze_case
from spatial_benchmark.evaluation.tools import vision_service
from spatial_benchmark.paths import REPOSITORY_ROOT

TOOL_PROMPT = (
    "You may inspect the original PNG files in images/ using local tools. "
    "For Python, create work/analysis.py and then run exactly ./compute. "
    "The Python tool runs from the workspace root and has Pillow, NumPy, and OpenCV. "
    "Answer from the supplied evidence."
)
CONFIG = {
    "version": 1,
    "editor": {"vimMode": False},
    "network": {"useHttp1ForAgent": True},
    "approvalMode": "allowlist",
    "sandbox": {
        "mode": "disabled",
        "networkAccess": "user_config_only",
        "readBoundary": "workspace",
    },
    "permissions": {
        "allow": [],
        "deny": [
            "WebFetch(*)",
            "WebSearch(*)",
            "Browser(*)",
            "Mcp(*)",
            "Read(~/**)",
            "Read(**/auth.json)",
        ],
    },
}
SAFE_ENV = {
    "HOME",
    "USER",
    "LOGNAME",
    "LANG",
    "LC_ALL",
    "TERM",
    "PATH",
    "HTTP_PROXY",
    "HTTPS_PROXY",
    "NO_PROXY",
    "http_proxy",
    "https_proxy",
    "no_proxy",
    "SSL_CERT_FILE",
    "SSL_CERT_DIR",
    "CURSOR_API_KEY",
    "CURSOR_AUTH_TOKEN",
}


def prepare(
    board: Path,
    output: Path,
    agent: Path,
    model: str,
    cases: list[int],
    timeout: float,
    resolved_model: str | None = None,
    transport: str = "headless",
    vision_assets: dict[str, str] | None = None,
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
    version = subprocess.check_output(
        [str(agent), "--version"], text=True, timeout=15
    ).strip()
    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        stage = Path(temporary) / "cursor"
        frozen = [
            freeze_case(row, stage / "inputs" / f"{row['number']:03}") for row in rows
        ]
        write_json(
            stage / "run.json",
            {
                "provider": "cursor",
                "transport": transport,
                "vision_assets": vision_assets,
                "protocol": PROTOCOL,
                "model": model,
                "resolved_model": resolved_model or model,
                "agent_version": version,
                "agent": str(agent),
                "timeout_seconds": timeout,
                "board_sha256": sha(original),
                "cases": frozen,
            },
        )
        stage.rename(output)
    print(f"Frozen {len(rows)} cases for {model} in {output}.", flush=True)


def capsule(
    agent: Path,
    model: str,
    workspace: Path,
    sdk_config: Path,
    compute_files: tuple[Path, Path] | None = None,
    vision_outputs: Path | None = None,
) -> list[str]:
    sandbox = shutil.which("bwrap")
    if not sandbox:
        raise CursorError(
            "Bubblewrap is required to keep scoring data outside the agent filesystem."
        )
    options = [
        sandbox,
        "--die-with-parent",
        "--unshare-pid",
        "--unshare-ipc",
        "--unshare-uts",
        "--dev",
        "/dev",
        "--dir",
        "/proc",
        "--tmpfs",
        "/tmp",
    ]
    for directory in ("/usr", "/bin", "/lib", "/lib64", "/etc"):
        if Path(directory).exists():
            options += ["--ro-bind", directory, directory]
    options += [
        "--ro-bind",
        str(agent.parent),
        "/opt/cursor-cli",
        "--bind",
        str(sdk_config),
        "/opt/cursor-config",
        "--bind",
        str(workspace),
        "/benchmark",
        "--ro-bind",
        str(workspace / "images"),
        "/benchmark/images",
        "--ro-bind",
        str(sdk_config / "sandbox.json"),
        "/benchmark/.cursor/sandbox.json",
        "--chdir",
        "/benchmark",
        "--setenv",
        "CURSOR_CONFIG_DIR",
        "/opt/cursor-config",
        "--setenv",
        "PATH",
        "/usr/bin:/bin",
    ]
    if compute_files:
        wrapper, socket = compute_files
        options += [
            "--ro-bind",
            str(wrapper),
            "/benchmark/compute",
            "--ro-bind",
            str(socket),
            "/benchmark/.compute.sock",
        ]
    if vision_outputs:
        options += ["--ro-bind", str(vision_outputs), "/benchmark/vision_outputs"]
    chat_state = sdk_config / "chat-state"
    chat_state.mkdir(exist_ok=True)
    options += ["--bind", str(chat_state), str(Path.home() / ".cursor")]
    for relative in (".config/cursor/auth.json", ".cursor/auth.json"):
        auth = Path.home() / relative
        if auth.is_file():
            options += ["--ro-bind", str(auth), str(auth)]
    return options + [
        f"/opt/cursor-cli/{agent.name}",
        "--sandbox",
        "disabled",
        "--model",
        model,
        "acp",
    ]


def prompt_blocks(
    root: Path, item: dict[str, Any], prompt: str
) -> list[dict[str, str]]:
    blocks: list[dict[str, str]] = []
    for position, record in enumerate(item["images"], start=1):
        pixels = (root / record["path"]).read_bytes()
        if sha(pixels) != record["sha256"]:
            raise ValueError(f"Frozen image changed at position {position}.")
        blocks.extend(
            [
                {"type": "text", "text": f"Image {position}"},
                {
                    "type": "image",
                    "mimeType": "image/png",
                    "data": base64.b64encode(pixels).decode(),
                },
            ]
        )
    return blocks + [
        {
            "type": "text",
            "text": TOOL_PROMPT + "\n\n" + prompt,
        }
    ]


def reported_usd(usage: list[dict[str, Any]]) -> float | None:
    for event in reversed(usage):
        cost = event.get("cost")
        if (
            isinstance(cost, dict)
            and cost.get("currency") == "USD"
            and isinstance(cost.get("amount"), (float, int))
        ):
            return float(cost["amount"])
    return None


def monthly_limit_reached(receipts: Path) -> bool:
    marker = "ActionRequiredError: You've reached your monthly usage limit"
    for log in (receipts / "stderr.log", receipts / "fallback" / "stderr.log"):
        if log.is_file() and marker in log.read_text(errors="replace"):
            return True
    return False


async def run_case(
    output: Path,
    config: dict[str, Any],
    row: dict[str, Any],
    work_root: Path,
    vision_gate: asyncio.Semaphore | None = None,
) -> bool:
    number = f"{row['number']:03}"
    result = output / "responses" / number / "result.json"
    if result.exists():
        return False
    started_utc = datetime.now(UTC).isoformat()
    started = time.monotonic()
    followup_started = None
    deadline = asyncio.get_running_loop().time() + config["timeout_seconds"]

    result.parent.mkdir(parents=True, exist_ok=True)
    root, item, question = case_input(output, row)
    transport = config.get("transport", "acp")
    blocks = prompt_blocks(root, item, question) if transport == "acp" else None
    vision_assets = config.get("vision_assets")
    if vision_assets and blocks is not None:
        blocks[-1]["text"] = f"{VISION_PROMPT}\n\n{blocks[-1]['text']}"
    write_json(
        result.parent / "request.json",
        {
            "provider": "cursor",
            "transport": transport,
            "protocol": PROTOCOL,
            "model": config["model"],
            "resolved_model": config["resolved_model"],
            "exploration_seconds": config["timeout_seconds"],
            "vision_enabled": bool(vision_assets),
            "manifest_sha256": row["manifest_sha256"],
            "prompt_sha256": row["prompt_sha256"],
            "images": [record["sha256"] for record in item["images"]],
        },
    )

    with TemporaryDirectory(prefix=f"case-{number}-", dir=work_root) as temporary:
        job = Path(temporary)
        workspace, sdk_config = job / "workspace", job / "config"
        images = workspace / "images"
        images.mkdir(parents=True)
        sdk_config.mkdir()
        for position, record in enumerate(item["images"], start=1):
            pixels = (root / record["path"]).read_bytes()
            if sha(pixels) != record["sha256"]:
                raise ValueError(f"Frozen image changed at position {position}.")
            (images / f"{position:02}.png").write_bytes(pixels)
        tool_policy = CONFIG
        if transport == "headless":
            tool_policy = CONFIG | {
                "permissions": CONFIG["permissions"] | {"allow": ["Shell(./compute)"]}
            }
        write_json(sdk_config / "cli-config.json", tool_policy)
        write_json(
            sdk_config / "sandbox.json",
            {"networkPolicy": {"default": "deny"}, "readBoundary": "workspace"},
        )

        try:
            sandbox = shutil.which("bwrap")
            if not sandbox:
                raise CursorError("Bubblewrap is required for Cursor evaluation.")
            async with AsyncExitStack() as stack:
                vision = None
                if vision_assets:
                    vision = await stack.enter_async_context(
                        vision_service.serve(
                            images,
                            job,
                            result.parent,
                            vision_assets,
                            vision_gate or asyncio.Semaphore(1),
                            deadline,
                        )
                    )
                compute_files = await stack.enter_async_context(
                    serve(sandbox, workspace, job, deadline, vision)
                )
                cmd = capsule(
                    Path(config["agent"]),
                    config["model"],
                    workspace,
                    sdk_config,
                    compute_files,
                    vision[1] if vision else None,
                )
                env = {
                    key: value for key, value in os.environ.items() if key in SAFE_ENV
                }
                if transport == "headless":
                    references = "\n".join(
                        f"Image {i}: @images/{i:02}.png"
                        for i in range(1, len(item["images"]) + 1)
                    )
                    prompt = (
                        f"Use the image Read tool to inspect these original images in order.\n{references}\n\n"
                        f"{TOOL_PROMPT}\n\n{question}"
                    )
                    if vision:
                        prompt = f"{VISION_PROMPT}\n\n{prompt}"
                    base_command = cmd[:-1] + [
                        "--trust",
                        "--print",
                        "--output-format",
                        "stream-json",
                    ]
                    try:
                        async with asyncio.timeout_at(deadline):
                            response = await evaluate_headless(
                                base_command + [prompt],
                                workspace,
                                env,
                                config["resolved_model"],
                                None,
                                result.parent,
                            )
                    except TimeoutError:
                        session = trace(result.parent / "events.jsonl")["session_id"]
                        if not session:
                            raise CursorError(
                                "Cursor timed out before creating a session."
                            ) from None
                        await stack.aclose()
                        followup_started = time.monotonic()
                        fallback = result.parent / "fallback"
                        fallback.mkdir(exist_ok=True)
                        (fallback / "prompt.txt").write_text(FINAL_PROMPT)
                        write_json(
                            sdk_config / "cli-config.json",
                            CONFIG
                            | {
                                "permissions": {
                                    "allow": [],
                                    "deny": [
                                        *CONFIG["permissions"]["deny"],
                                        "Shell(*)",
                                        "Read(*)",
                                        "Write(*)",
                                    ],
                                }
                            },
                        )
                        followup_command = capsule(
                            Path(config["agent"]),
                            config["model"],
                            workspace,
                            sdk_config,
                        )[:-1] + [
                            "--trust",
                            "--print",
                            "--output-format",
                            "stream-json",
                            "--resume",
                            session,
                            "--mode",
                            "ask",
                            FINAL_PROMPT,
                        ]
                        response = await evaluate_headless(
                            followup_command,
                            workspace,
                            env,
                            config["resolved_model"],
                            None,
                            fallback,
                        )
                        if response["cursor_session_id"] != session:
                            raise CursorError(
                                "Cursor's final turn did not resume the original session."
                            )
                        response["answer_stage"] = "fallback"
                else:
                    assert blocks is not None
                    async with asyncio.timeout_at(deadline):
                        response = await evaluate(
                            cmd,
                            workspace,
                            "/benchmark",
                            env,
                            True,
                            blocks,
                            config["resolved_model"],
                            config["timeout_seconds"],
                            result.parent,
                            allow_compute=True,
                        )
        except (CursorError, TimeoutError, OSError) as exc:
            response = {
                "answer": None,
                "status": "timeout"
                if isinstance(exc, TimeoutError)
                else "request_error",
                "error": str(exc),
                "prediction": None,
                "reported_usd": None,
            }
        else:
            completed = response["stop_reason"] == "end_turn"
            provider_error = response.get("provider_error") or (
                response["answer"]
                .strip()
                .startswith(("Error: RetriableError:", "Error: NonRetriableError:"))
            )
            prediction = (
                parse_boxed(
                    response["answer"],
                    item["options"],
                    multiple_select=item.get("answer_format") == "multiple_select",
                )
                if completed and not provider_error
                else None
            )
            response.update(
                status="request_error"
                if provider_error
                else "parsed"
                if prediction
                else "format_error"
                if completed
                else "incomplete",
                prediction=prediction,
                reported_usd=reported_usd(response["usage_events"]),
            )
    if transport == "headless":
        response["primary_trace"] = trace(result.parent / "events.jsonl")
        fallback_log = result.parent / "fallback" / "events.jsonl"
        if fallback_log.exists():
            response["fallback_trace"] = trace(fallback_log)
    quota_block = response["status"] == "request_error" and monthly_limit_reached(
        result.parent
    )
    if quota_block:
        response["status"] = "quota_unavailable"
        response["error"] = "Cursor reported that the monthly usage limit was reached."

    finished = time.monotonic()
    response["exploration_seconds"] = round((followup_started or finished) - started, 2)
    response["followup_seconds"] = (
        round(finished - followup_started, 2) if followup_started is not None else None
    )
    write_json(
        result,
        response
        | {
            "case_id": row["case_id"],
            "manifest_sha256": row["manifest_sha256"],
            "model": config["model"],
            "started_utc": started_utc,
            "finished_utc": datetime.now(UTC).isoformat(),
            "seconds": round(finished - started, 2),
        },
    )
    print(f"{number} {response['prediction'] or response['status']}", flush=True)
    return quota_block


async def run(output: Path, jobs: int, cases: list[int]) -> None:
    config = read_json(output / "run.json")
    version = subprocess.check_output(
        [config["agent"], "--version"], text=True, timeout=15
    ).strip()
    if version != config["agent_version"]:
        raise ValueError("The Cursor CLI version differs from the frozen run.")
    vision_assets = config.get("vision_assets") or {}
    if worker_socket := vision_assets.get("worker_socket"):
        if await vision_service.resident_assets(Path(worker_socket)) != vision_assets:
            raise ValueError("The resident vision worker differs from the frozen run.")
    rows = [row for row in config["cases"] if not cases or row["number"] in cases]
    if not rows or (cases and {row["number"] for row in rows} != set(cases)):
        raise ValueError("The requested cases must belong to this frozen run.")
    gate = asyncio.Semaphore(jobs)
    vision_gate = asyncio.Semaphore(1)
    with (
        (output / "cursor.lock").open("w") as lock,
        TemporaryDirectory(prefix="spatial-cursor-") as scratch,
    ):
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        if all(
            (output / "responses" / f"{row['number']:03}" / "result.json").is_file()
            for row in rows
        ):
            return
        catalog = subprocess.run(
            [config["agent"], "models"], capture_output=True, text=True, timeout=30
        )
        if catalog.returncode or not catalog.stdout.strip():
            raise CursorError(
                "Cursor could not load the account model catalog. Check CLI authorization and connectivity before starting the run."
            )
        selectors = {
            line.partition(" - ")[0].strip()
            for line in catalog.stdout.splitlines()
            if " - " in line
        }
        if config["model"] not in selectors:
            raise CursorError(f"The account catalog does not list {config['model']!r}.")

        quota_blocked = asyncio.Event()

        async def worker(row: dict[str, Any]) -> None:
            async with gate:
                if quota_blocked.is_set():
                    return
                if await run_case(output, config, row, Path(scratch), vision_gate):
                    quota_blocked.set()

        await asyncio.gather(*(worker(row) for row in rows))
        if quota_blocked.is_set():
            raise CursorError(
                "The account reached its monthly usage limit. Pending cases were not dispatched."
            )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    freeze = sub.add_parser("prepare")
    freeze.add_argument("board", type=Path)
    freeze.add_argument("output", type=Path)
    freeze.add_argument("--agent", type=Path, required=True)
    freeze.add_argument("--model", required=True)
    freeze.add_argument(
        "--resolved-model", help="Exact model ID or name reported by the transport."
    )
    freeze.add_argument("--transport", choices=("acp", "headless"), default="headless")
    vision = freeze.add_mutually_exclusive_group()
    vision.add_argument("--vision-device", choices=("cpu", "cuda"))
    vision.add_argument("--vision-worker", type=Path)
    freeze.add_argument("--case", type=int, action="append", required=True)
    freeze.add_argument("--timeout", type=float, default=900)
    execute = sub.add_parser("run")
    execute.add_argument("output", type=Path)
    execute.add_argument("--jobs", type=int, default=3)
    execute.add_argument("--case", type=int, action="append", default=[])
    sub.add_parser("score").add_argument("output", type=Path)
    args = parser.parse_args()
    match args.command:
        case "prepare":
            if not 0 < args.timeout < float("inf"):
                parser.error("--timeout must be positive.")
            vision_assets = None
            if args.vision_worker:
                vision_assets = asyncio.run(
                    vision_service.resident_assets(args.vision_worker)
                )
            elif args.vision_device:
                vision_assets = vision_service.local_assets(
                    REPOSITORY_ROOT, args.vision_device
                )
            prepare(
                args.board,
                args.output.resolve(),
                args.agent.resolve(strict=True),
                args.model,
                args.case,
                args.timeout,
                args.resolved_model,
                args.transport,
                vision_assets,
            )
        case "run":
            if args.jobs < 1:
                parser.error("--jobs must be positive.")
            try:
                asyncio.run(run(args.output.resolve(), args.jobs, args.case))
            except CursorError as exc:
                parser.exit(1, f"Cursor evaluation: {exc}\n")
        case "score":
            score(args.output.resolve())


if __name__ == "__main__":
    main()
