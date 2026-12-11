"""Compare the two prediction locks for a frozen answer-changing study."""

import argparse
from collections import Counter
from pathlib import Path
from statistics import median
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json

Record = dict[str, Any]


def arm_outcomes(
    directory: Path, pairs: list[Record], arm: str
) -> tuple[Record, dict[int, Record]]:
    config = read_json(directory / "run.json")
    frozen = {row["number"]: row for row in config["cases"]}
    scores = read_json(directory / "scores.json")
    scored = {row["number"]: row for row in scores["items"]}
    if (
        sha((directory / "prediction-lock.json").read_bytes())
        != scores["prediction_lock_sha256"]
    ):
        raise ValueError(f"The {arm} prediction lock changed after scoring.")

    numbers = {pair["number"] for pair in pairs}
    if (
        frozen.keys() != numbers
        or scored.keys() != numbers
        or len(config["cases"]) != len(numbers)
        or len(scores["items"]) != len(numbers)
    ):
        raise ValueError(f"The {arm} run must score every frozen pair exactly once.")

    for pair in pairs:
        number = pair["number"]
        row = frozen[number]
        result = scored[number]
        if (
            row["case_id"] != pair["case_id"]
            or row["prompt_sha256"] != pair["prompt_sha256"]
            or row["manifest_sha256"] != pair[f"{arm}_manifest_sha256"]
            or row["proof_sha256"] != pair["proof_sha256"]
            or row.get("proof_variant", "base") != arm
            or result["answer"] != pair["answers"][arm]
        ):
            raise ValueError(
                f"The {arm} scored receipt differs from pair {number:03d}."
            )

    return config, scored


def rollup(cases: list[Record]) -> Record:
    outcomes = Counter(case["outcome"] for case in cases)
    both = outcomes["both_correct"]
    base = both + outcomes["base_only"]
    twin = both + outcomes["twin_only"]
    return {
        "pairs": len(cases),
        "base_correct": base,
        "twin_correct": twin,
        "both_correct": both,
        "base_only": outcomes["base_only"],
        "twin_only": outcomes["twin_only"],
        "neither_correct": outcomes["neither_correct"],
        "base_statuses": dict(Counter(case["base"]["status"] for case in cases)),
        "twin_statuses": dict(Counter(case["twin"]["status"] for case in cases)),
        "changed_valid_predictions": sum(
            case["base"]["prediction"] is not None
            and case["twin"]["prediction"] is not None
            and case["base"]["prediction"] != case["twin"]["prediction"]
            for case in cases
        ),
    }


def compare(study: Path, base_run: Path, twin_run: Path) -> Record:
    manifest = read_json(study)
    pairs = manifest["pairs"]
    base_config, bases = arm_outcomes(base_run, pairs, "base")
    twin_config, twins = arm_outcomes(twin_run, pairs, "twin")
    matched_settings = (
        "provider",
        "opencode_route",
        "resolved_model",
        "model_settings",
        "agent_version",
        "timeout_seconds",
        "vision_assets",
        "tool_prompt_sha256",
        "followup_prompt_sha256",
        "protocol",
    )
    if any(base_config.get(key) != twin_config.get(key) for key in matched_settings):
        raise ValueError("The base and twin ran with different system configurations.")

    cases = []
    outcomes = {
        (True, True): "both_correct",
        (True, False): "base_only",
        (False, True): "twin_only",
        (False, False): "neither_correct",
    }
    fields = (
        "answer",
        "prediction",
        "status",
        "answer_stage",
        "seconds",
        "receipt_sha256",
    )
    for pair in pairs:
        number = pair["number"]
        base, twin = bases[number], twins[number]
        cases.append(
            {
                "number": number,
                "case_id": pair["case_id"],
                "tier": pair["tier"],
                "intervention_stage": pair["intervention_stage"],
                "outcome": outcomes[
                    base["status"] == "correct", twin["status"] == "correct"
                ],
                "base": {key: base[key] for key in fields},
                "twin": {key: twin[key] for key in fields},
            }
        )

    return {
        "model": base_config["resolved_model"],
        "provider": base_config["provider"],
        "cohort_sha256": manifest["cohort_sha256"],
        "overall": rollup(cases),
        "by_intervention_stage": {
            stage: rollup([row for row in cases if row["intervention_stage"] == stage])
            for stage in ("state_recovery", "geometric_judgment")
        },
        "by_tier": {
            tier: rollup([row for row in cases if row["tier"] == tier])
            for tier in ("easy", "medium", "hard")
        },
        "median_seconds": {
            arm: median(case[arm]["seconds"] for case in cases)
            for arm in ("base", "twin")
        },
        "followup_items": {
            arm: sum(case[arm]["answer_stage"] == "fallback" for case in cases)
            for arm in ("base", "twin")
        },
        "cases": cases,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pairs", type=Path)
    parser.add_argument("base_run", type=Path)
    parser.add_argument("twin_run", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    write_json(args.output, compare(args.pairs, args.base_run, args.twin_run))


if __name__ == "__main__":
    main()
