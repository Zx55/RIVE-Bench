"""Join frozen difficulty tiers to exact-version boxed evaluation receipts."""

import argparse
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.evaluation.answer import PROTOCOL
from spatial_benchmark.evaluation.direct.vllm import CONTEXT
from spatial_benchmark.evaluation.prompt import question_prompt
from spatial_benchmark.evaluation.direct.settings import model_settings
from spatial_benchmark.evaluation.direct.runner import CONDITIONS

PacketKey = tuple[str, str, str, str]
Result = dict[str, Any]
END_STATUSES = {
    "correct",
    "wrong",
    "incomplete",
    "unexpected_tools",
    "format_error",
    "no_answer",
}


def load_results(runs: list[Path]) -> dict[PacketKey, dict[str, Result]]:
    results: dict[PacketKey, dict[str, Result]] = {}
    settings = {model: model_settings(model) for model in CONDITIONS}
    for path in runs:
        config = read_json(path / "run.json")
        if (
            config["protocol"] != PROTOCOL
            or config["qwen_context"] != CONTEXT
            or config["settings"] != settings
        ):
            raise ValueError(f"Incompatible boxed evaluation settings in {path}.")

        scores = read_json(path / "scores.json")
        lock = path / "prediction-lock.json"
        if scores["prediction_lock_sha256"] != sha(lock.read_bytes()):
            raise ValueError(f"Prediction lock hash differs for {path}.")
        predictions = read_json(lock)
        records = {row["number"]: row for row in config["cases"]}

        for item in scores["items"]:
            number = item["number"]
            request = records[number]
            key = (
                request["case_id"],
                request["manifest_sha256"],
                request["prompt_sha256"],
                item["answer"],
            )
            matches = results.setdefault(key, {})
            for model in CONDITIONS:
                result = item[model]
                observed = predictions[f"{number:03d}"][model]
                if result.get("result_sha256") != observed.get("result_sha256") or (
                    result["prediction"] != observed["prediction"]
                ):
                    raise ValueError(
                        f"Score and prediction lock disagree in {path}, {number}."
                    )
                if result["status"] in END_STATUSES:
                    status = observed["status"]
                    if status == "parsed":
                        status = (
                            "correct"
                            if result["prediction"] == item["answer"]
                            else "wrong"
                        )
                    if result["status"] != status:
                        raise ValueError(
                            f"Score and prediction lock statuses differ in {path}, {number}."
                        )
                    matches.setdefault(
                        model,
                        {
                            "status": status,
                            "prediction": result["prediction"],
                            "run": str(path.resolve()),
                            "result_sha256": result["result_sha256"],
                        },
                    )
    return results


def build_report(board: Path, ranking: Path, runs: list[Path], output: Path) -> None:
    ranked = read_json(ranking)
    ranks = {row["number"]: row for row in ranked["cases"]}
    items = read_json(board)["cases"]
    numbers = {row["number"] for row in items}
    if (
        numbers != ranks.keys()
        or len(numbers) != len(items)
        or len(ranks) != len(ranked["cases"])
    ):
        raise ValueError("Board and ranking must describe the same unique cases.")

    results = load_results(runs)
    cases = []
    for row in items:
        number = row["number"]
        rank = ranks[number]
        case_id = row["case_id"]
        manifest = Path(row["item"]) / "item.json"
        packet_sha = sha(manifest.read_bytes())
        if (
            row["manifest_sha256"] != packet_sha
            or rank["packet_sha256"] != packet_sha
            or rank["case_id"] != case_id
        ):
            raise ValueError(f"Board, packet and ranking disagree for {number}.")

        receipt = read_json(Path(row["proof"]))
        if (
            receipt["case_id"] != case_id
            or receipt["source_results"]["base"] != "conditional"
        ):
            raise ValueError(f"No checked source verdict for {number}.")
        answer = receipt["archived_answers"]["base"]
        prompt_sha = sha(question_prompt(read_json(manifest)).encode())
        cases.append(
            rank
            | {
                "answer": answer,
                "models": results.get((case_id, packet_sha, prompt_sha, answer), {}),
            }
        )

    summary = {}
    for tier in ("easy", "medium", "hard", "total"):
        group = [row for row in cases if tier == "total" or row["tier"] == tier]
        models = {}
        for model in CONDITIONS:
            evaluated = [
                row["models"][model] for row in group if model in row["models"]
            ]
            models[model] = {
                "correct": sum(result["status"] == "correct" for result in evaluated),
                "evaluated": len(evaluated),
                "missing": [
                    row["number"] for row in group if model not in row["models"]
                ],
            }
        summary[tier] = {"items": len(group), "models": models}

    write_json(
        output,
        {
            "board": str(board.resolve()),
            "ranking": str(ranking.resolve()),
            "rubric": ranked["rubric"],
            "runs": [str(run.resolve()) for run in runs],
            "summary": summary,
            "cases": cases,
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("ranking", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument(
        "--run",
        type=Path,
        action="append",
        required=True,
        help="Archive in priority order, with the first exact receipt selected.",
    )
    args = parser.parse_args()
    build_report(args.board, args.ranking, args.run, args.output)


if __name__ == "__main__":
    main()
