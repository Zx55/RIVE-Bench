"""Rank frozen benchmark items by their private structural difficulty profiles."""

import argparse
from dataclasses import asdict, dataclass, replace
import json
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha, write_json
from spatial_benchmark.dataset.authoring.difficulty import (
    LEGACY_RUBRIC,
    RUBRIC,
    DifficultyScore,
    Rubric,
    Tier,
    score_profile,
)
from spatial_benchmark.dataset.authoring.registry import CASES
from spatial_benchmark.dataset.cases.archives import standby_case


@dataclass(frozen=True)
class FrozenItem:
    number: int
    case_id: str
    previous_tier: str
    packet_sha256: str
    image_count: int
    directory: Path


def load_items(run: Path) -> dict[int, FrozenItem]:
    records = json.loads((run / "run.json").read_bytes())["cases"]
    items = {}
    for row in records:
        number = row["number"]
        if number in items:
            raise ValueError(f"{run} repeats case {number}.")
        items[number] = FrozenItem(
            number,
            row["case_id"],
            row["tier"],
            row["manifest_sha256"],
            row["image_count"],
            run / "inputs" / f"{number:03d}",
        )
    return items


def load_board(board: Path) -> dict[int, FrozenItem]:
    records = json.loads(board.read_bytes())["cases"]
    items = {}
    for row in records:
        number = row["number"]
        if number in items:
            raise ValueError(f"{board} repeats case {number}.")
        directory = Path(row["item"])
        images = json.loads((directory / "item.json").read_bytes())["images"]
        items[number] = FrozenItem(
            number,
            row["case_id"],
            row["tier_target"],
            row["manifest_sha256"],
            len(images),
            directory,
        )
    return items


def score_item(item: FrozenItem, *, rubric: Rubric = RUBRIC) -> DifficultyScore:
    case = CASES.get(item.case_id)
    if case is None:
        case = standby_case(item.case_id)
    profile = case.difficulty_profile
    if profile is None:
        raise ValueError(f"No difficulty profile for {item.case_id}.")
    manifest = (item.directory / "item.json").read_bytes()
    if (
        sha(manifest) != item.packet_sha256
        or profile.packet_sha256 != item.packet_sha256
    ):
        raise ValueError(f"Difficulty profile is not bound to {item.directory}.")
    images = json.loads(manifest)["images"]
    if len(images) != item.image_count:
        raise ValueError(f"Difficulty profile image count differs for {item.case_id}.")
    positions = profile.source_positions
    if positions is None and len(images) != len(profile.sources):
        raise ValueError(f"Describe the sufficient subset for {item.case_id}.")
    score = score_profile(profile, rubric=rubric)
    if positions is not None and positions[-1] > len(images):
        raise ValueError(
            f"Difficulty profile refers outside the packet for {item.case_id}."
        )
    for image in images:
        name = Path(image["path"])
        if (
            name.name != image["path"]
            or sha((item.directory / name).read_bytes()) != image["sha256"]
        ):
            raise ValueError(f"Original image does not match its manifest: {name}")
    return score


def ranking_key(pair: tuple[FrozenItem, DifficultyScore]) -> tuple[int, ...]:
    item, score = pair
    key = (-score.total, -score.core, -score.dependency)
    if score.rubric == LEGACY_RUBRIC:
        return (*key, -score.join_count, item.number)
    return (*key, item.number)


def rank_items(
    scored: list[tuple[FrozenItem, DifficultyScore]],
) -> list[tuple[FrozenItem, DifficultyScore, Tier]]:
    if len({score.rubric for _, score in scored}) > 1:
        raise ValueError("Use a single rubric for the entire ranking.")
    ordered = sorted(scored, key=ranking_key)
    outer_size = (3 * len(ordered) + 5) // 10
    medium_end = len(ordered) - outer_size
    assigned = []
    for position, (item, score) in enumerate(ordered):
        tier: Tier = "medium"
        if position < outer_size:
            tier = "hard"
        elif position >= medium_end:
            tier = "easy"
        assigned.append((item, score, tier))
    return assigned


def build_report(
    run: Path,
    replacements: list[Path],
    output: Path,
    *,
    board: bool = False,
    rubric: Rubric = RUBRIC,
) -> None:
    items = load_board(run) if board else load_items(run)
    replaced = set()
    for replacement in replacements:
        for number, item in load_items(replacement).items():
            if number in replaced or number not in items:
                raise ValueError(f"Invalid replacement case number {number}.")
            if item.case_id != items[number].case_id:
                raise ValueError(f"Replacement changes the identity of case {number}.")
            items[number] = replace(item, previous_tier=items[number].previous_tier)
            replaced.add(number)
    if not items:
        raise ValueError("The run contains no frozen cases.")

    ranked = rank_items(
        [(item, score_item(item, rubric=rubric)) for item in items.values()]
    )
    cases = [
        {
            "rank": position,
            "number": item.number,
            "case_id": item.case_id,
            "packet_sha256": item.packet_sha256,
            "images": item.image_count,
            "previous_tier": item.previous_tier,
            "replaced": item.number in replaced,
            **asdict(score),
            "core": score.core,
            "load": score.load,
            "total": score.total,
            "tier": tier,
        }
        for position, (item, score, tier) in enumerate(ranked, 1)
    ]
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(
        output,
        {
            "rubric": rubric,
            "board" if board else "run": str(run),
            "replacements": [str(path) for path in replacements],
            "cases": cases,
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="Evaluation run or frozen board.")
    parser.add_argument("output", type=Path, help="Private JSON report path.")
    parser.add_argument(
        "--board", action="store_true", help="Rank a frozen authoring board."
    )
    parser.add_argument("--rubric", choices=(RUBRIC, LEGACY_RUBRIC), default=RUBRIC)
    parser.add_argument(
        "--replace-run",
        type=Path,
        action="append",
        default=[],
        help="Use revised frozen packets from this run for the same case numbers.",
    )
    args = parser.parse_args()
    build_report(
        args.run, args.replace_run, args.output, board=args.board, rubric=args.rubric
    )


if __name__ == "__main__":
    main()
