"""Freeze, run and score a direct evaluation on an authoring board."""

import argparse
import fcntl
import json
import time
from collections import Counter
from collections.abc import Callable
from concurrent.futures import ThreadPoolExecutor
from functools import partial
from pathlib import Path
from queue import Empty, Queue
from tempfile import TemporaryDirectory
from typing import Any

import httpx

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.evaluation.answer import PROTOCOL, parse_boxed
from spatial_benchmark.evaluation.direct.responses import (
    RESPONSES_API,
    infer_sol,
    preflight_sol,
    responses_credential,
)
from spatial_benchmark.evaluation.direct.settings import model_settings
from spatial_benchmark.evaluation.direct.vllm import CONTEXT, infer_qwen, preflight_qwen
from spatial_benchmark.evaluation.packets import case_input, freeze_case, gold

CONDITIONS = ("qwen", "sol")
Infer = Callable[[Path, dict[str, Any], Path], dict[str, Any]]


def prepare(board: Path, output: Path) -> None:
    board_data = board.read_bytes()
    rows = json.loads(board_data)["cases"]
    numbers = [row["number"] for row in rows]
    if not numbers or len(numbers) != len(set(numbers)):
        raise ValueError("The board needs nonempty, unique frozen cases.")

    output.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=output.parent) as temporary:
        stage = Path(temporary) / "evaluation"
        cases = [
            freeze_case(row, stage / "inputs" / f"{row['number']:03d}") for row in rows
        ]
        write_json(
            stage / "run.json",
            {
                "protocol": PROTOCOL,
                "board_sha256": sha(board_data),
                "qwen_context": CONTEXT,
                "settings": {
                    condition: model_settings(condition) for condition in CONDITIONS
                },
                "cases": cases,
            },
        )
        stage.rename(output)
    print(f"Frozen {len(cases)} cases in {output}.", flush=True)


def check_checkpoint(
    output: Path, row: dict[str, Any], condition: str
) -> dict[str, Any]:
    if not (output / "result.json").exists():
        raise FileNotFoundError(output / "result.json")
    result = read_json(output / "result.json")
    if (
        result["manifest_sha256"] != row["manifest_sha256"]
        or result["prompt_sha256"] != row["prompt_sha256"]
        or result["protocol"] != PROTOCOL
        or result["settings"] != model_settings(condition)
    ):
        raise ValueError(f"Result does not match the frozen request: {output}")
    return result


def run_case(
    output: Path,
    row: dict[str, Any],
    condition: str,
    endpoint: str,
    auth: str | None,
    infer: Infer,
) -> None:
    number = f"{row['number']:03d}"
    destination = output / "responses" / condition / number
    destination.mkdir(parents=True, exist_ok=True)
    if (destination / "result.json").exists():
        check_checkpoint(destination, row, condition)
        return

    root, item, prompt = case_input(output, row)
    settings = model_settings(condition)
    metadata = {
        "protocol": PROTOCOL,
        "settings": settings,
        "manifest_sha256": row["manifest_sha256"],
        "prompt_sha256": row["prompt_sha256"],
    }
    write_json(
        destination / "request.json",
        metadata | {"prompt": prompt, "endpoint": endpoint, "auth": auth, "tools": []},
    )
    start = time.monotonic()
    try:
        result = infer(root, item, destination)
    except (httpx.HTTPError, RuntimeError) as error:
        write_json(
            destination / "error.json",
            {"type": type(error).__name__, "message": str(error)},
        )
        print(f"{condition} {number} request error: {error}", flush=True)
        return

    if result["accepted"]:
        result["prediction"] = parse_boxed(
            result["answer"],
            item["options"],
            multiple_select=item.get("answer_format") == "multiple_select",
        )
    else:
        result["prediction"] = None
    result["seconds"] = round(time.monotonic() - start, 2)
    write_json(destination / "result.json", result | metadata)
    print(
        f"{condition} {number} {result['prediction'] or result['finish_reason']} "
        f"({result['seconds']:.1f}s)",
        flush=True,
    )


def consume(
    pending: Queue[dict[str, Any]],
    output: Path,
    condition: str,
    endpoint: str,
    auth: str | None,
    infer: Infer,
) -> None:
    while True:
        try:
            row = pending.get_nowait()
        except Empty:
            return
        run_case(output, row, condition, endpoint, auth, infer)


def run(
    output: Path, condition: str, urls: list[str], jobs: int, cases: list[int]
) -> None:
    configuration = read_json(output / "run.json")
    if configuration["protocol"] != PROTOCOL or configuration["settings"][
        condition
    ] != model_settings(condition):
        raise ValueError("The evaluation protocol or model settings changed.")
    rows = [
        row for row in configuration["cases"] if not cases or row["number"] in cases
    ]
    if not rows or (cases and {row["number"] for row in rows} != set(cases)):
        raise ValueError("The selected cases must be in the frozen evaluation.")

    workers: list[tuple[str, str | None, Infer]]
    if condition == "qwen":
        urls = urls or ["http://127.0.0.1:8896/v1"]
        with ThreadPoolExecutor(max_workers=len(urls)) as executor:
            list(executor.map(preflight_qwen, urls))
        workers = [(url, None, partial(infer_qwen, url)) for url in urls]
    else:
        token, auth = responses_credential()
        preflight_sol(token)
        workers = [(RESPONSES_API, auth, partial(infer_sol, token))]

    pending: Queue[dict[str, Any]] = Queue()
    for row in sorted(rows, key=lambda row: -row["image_count"]):
        pending.put(row)

    with (output / f"{condition}.lock").open("w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        with ThreadPoolExecutor(max_workers=len(workers) * jobs) as executor:
            futures = [
                executor.submit(consume, pending, output, condition, *worker)
                for worker in workers
                for _ in range(jobs)
            ]
            for future in futures:
                future.result()

        unfinished = [
            row["number"]
            for row in rows
            if not (
                output
                / "responses"
                / condition
                / f"{row['number']:03d}"
                / "result.json"
            ).exists()
        ]
        if unfinished:
            raise RuntimeError(
                f"{condition} has request failures on cases {unfinished}."
            )


def observed(output: Path, row: dict[str, Any], condition: str) -> dict[str, Any]:
    directory = output / "responses" / condition / f"{row['number']:03d}"
    if not (directory / "result.json").exists():
        status = "request_error" if (directory / "error.json").exists() else "pending"
        return {"status": status, "prediction": None}

    result = check_checkpoint(directory, row, condition)
    if result["tools"]:
        status = "unexpected_tools"
    elif not result["accepted"]:
        status = "incomplete"
    elif not result["prediction"]:
        status = "format_error" if (result["answer"] or "").strip() else "no_answer"
    else:
        status = "parsed"
    return {
        "status": status,
        "prediction": result["prediction"],
        "result_sha256": sha((directory / "result.json").read_bytes()),
        "seconds": result["seconds"],
        "usage": result["usage"],
    }


def score(output: Path) -> None:
    configuration = read_json(output / "run.json")
    cases = configuration["cases"]
    predictions = {
        f"{row['number']:03d}": {
            condition: observed(output, row, condition) for condition in CONDITIONS
        }
        for row in cases
    }
    lock = output / "prediction-lock.json"
    write_json(lock, predictions)

    totals: dict[str, Counter[str]] = {condition: Counter() for condition in CONDITIONS}
    tiers: dict[str, dict[str, Counter[str]]] = {
        condition: {} for condition in CONDITIONS
    }
    paired: Counter[str] = Counter()
    items = []
    for row in cases:
        number = f"{row['number']:03d}"
        answer = gold(row)
        verdicts = {}
        for condition in CONDITIONS:
            prediction = predictions[number][condition]
            status = prediction["status"]
            if status == "parsed":
                status = "correct" if prediction["prediction"] == answer else "wrong"
            totals[condition][status] += 1
            tiers[condition].setdefault(row["tier"], Counter())[status] += 1
            verdicts[condition] = prediction | {"status": status}

        if all(
            value["status"] not in {"pending", "request_error"}
            for value in verdicts.values()
        ):
            result = tuple(
                verdicts[condition]["status"] == "correct" for condition in CONDITIONS
            )
            paired[
                {
                    (True, True): "both_correct",
                    (True, False): "qwen_only",
                    (False, True): "sol_only",
                    (False, False): "both_wrong",
                }[result]
            ] += 1
        items.append(
            {"number": row["number"], "tier": row["tier"], "answer": answer, **verdicts}
        )

    summary = {"n": len(cases), "totals": totals, "tiers": tiers, "paired": paired}
    write_json(
        output / "scores.json",
        summary | {"prediction_lock_sha256": sha(lock.read_bytes()), "items": items},
    )
    print(json.dumps(summary, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    freeze = commands.add_parser("prepare")
    freeze.add_argument("board", type=Path)
    freeze.add_argument("output", type=Path)

    inference = commands.add_parser("run")
    inference.add_argument("output", type=Path)
    inference.add_argument("condition", choices=CONDITIONS)
    inference.add_argument("--qwen-url", action="append", default=[])
    inference.add_argument("--jobs", default=2, type=int)
    inference.add_argument("--case", action="append", default=[], type=int)
    inference.add_argument(
        "--env-file", type=Path, help="Optional Sol credential file in dotenv format."
    )
    commands.add_parser("score").add_argument("output", type=Path)
    args = parser.parse_args()

    match args.command:
        case "prepare":
            prepare(args.board, args.output)
        case "run":
            if args.jobs < 1:
                parser.error("--jobs must be positive.")
            if args.env_file is not None:
                if args.condition != "sol" or not args.env_file.is_file():
                    parser.error(
                        "--env-file requires an existing file and the Sol condition."
                    )
                from dotenv import load_dotenv

                load_dotenv(args.env_file, override=False)
            run(args.output, args.condition, args.qwen_url, args.jobs, args.case)
        case "score":
            score(args.output)


if __name__ == "__main__":
    main()
