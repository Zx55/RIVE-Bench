"""Summarize private question tags against a manifest-matched cohort report."""

import argparse
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json

CATALOG = Path(__file__).with_suffix(".json")
AXES = ("question_type", "reasoning_tags")
TIERS = ("easy", "medium", "hard")
MOTION_REFINEMENTS = {"interior_extremum", "event_windows", "coupled_motion"}


def accuracy_counts(
    items: list[dict[str, Any]], models: tuple[str, ...]
) -> dict[str, dict[str, int]]:
    accuracy = {}
    for model in models:
        scored = [item["models"][model] for item in items if model in item["models"]]
        accuracy[model] = {
            "evaluated": len(scored),
            "correct": sum(row["status"] == "correct" for row in scored),
        }
    return accuracy


def summarize(items: list[dict[str, Any]], models: tuple[str, ...]) -> dict[str, Any]:
    groups = {tier: [item for item in items if item["tier"] == tier] for tier in TIERS}
    return {
        "items": len(items),
        "tiers": {tier: len(group) for tier, group in groups.items()},
        "accuracy": accuracy_counts(items, models),
        "accuracy_by_tier": {
            tier: accuracy_counts(group, models) for tier, group in groups.items()
        },
        "case_numbers": sorted(item["number"] for item in items),
    }


def build_report(cohort: Path, output: Path, *, catalog: Path = CATALOG) -> None:
    metadata = read_json(catalog)
    data = read_json(cohort)
    definitions = metadata["definitions"]
    assignments = metadata["cases"]
    items = data["cases"]
    if set(definitions) != set(AXES):
        raise ValueError("The catalog must define both tag axes.")
    if len({item["case_id"] for item in items}) != len(items) or len(
        {item["number"] for item in items}
    ) != len(items):
        raise ValueError("The cohort must contain unique case IDs and numbers.")

    for case_id, row in assignments.items():
        for axis in AXES:
            tags = row[axis]
            if (
                not isinstance(tags, list)
                or any(not isinstance(tag, str) for tag in tags)
                or len(set(tags)) != len(tags)
                or (set(tags) - definitions[axis].keys())
            ):
                raise ValueError(f"Invalid {axis} tags for {case_id}.")
        if not row["question_type"]:
            raise ValueError(f"No question type assigned to {case_id}.")
        reasoning = set(row["reasoning_tags"])
        if reasoning & MOTION_REFINEMENTS and "continuous_motion" not in reasoning:
            raise ValueError(f"Missing continuous_motion parent tag for {case_id}.")

    models = tuple(data["summary"]["total"]["models"])
    groups = {axis: {tag: [] for tag in definitions[axis]} for axis in AXES}
    intersections: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for item in items:
        case_id = item["case_id"]
        row = assignments.get(case_id)
        if row is None or row["manifest_sha256"] != item["packet_sha256"]:
            raise ValueError(f"Missing or stale annotation for {case_id}.")
        for axis in AXES:
            for tag in row[axis]:
                groups[axis][tag].append(item)
        for question in row["question_type"]:
            for reasoning in row["reasoning_tags"]:
                intersections.setdefault((question, reasoning), []).append(item)

    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(
        output,
        {
            "taxonomy": metadata["taxonomy"],
            "rubric": data["rubric"],
            "catalog_sha256": sha(catalog.read_bytes()),
            "cohort_sha256": sha(cohort.read_bytes()),
            "cohort": summarize(items, models),
            "groups": {
                axis: {tag: summarize(rows, models) for tag, rows in tags.items()}
                for axis, tags in groups.items()
            },
            "intersections": [
                {"question_type": q, "reasoning_tag": r, **summarize(rows, models)}
                for (q, r), rows in sorted(intersections.items())
            ],
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohort", type=Path, help="Exact-version cohort accuracy JSON.")
    parser.add_argument("output", type=Path, help="Private coverage report JSON.")
    parser.add_argument("--catalog", type=Path, default=CATALOG)
    args = parser.parse_args()
    build_report(args.cohort, args.output, catalog=args.catalog)


if __name__ == "__main__":
    main()
