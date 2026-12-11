"""Freeze and verify matched benchmark and answer-changing image packets."""

import argparse
import json
import tarfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from spatial_benchmark.ablation.answer_change.proofs import (
    check_verdicts,
    proof_files,
    replay,
)
from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.evaluation.packets import freeze_case
from spatial_benchmark.evaluation.prompt import question_prompt

Record = dict[str, Any]
COHORT = Path(__file__).with_name("cohort.json")


def archive_bytes(archive: tarfile.TarFile, path: Path) -> bytes:
    member = archive.getmember(f"./{path.as_posix()}")
    if not member.isfile():
        raise ValueError(f"Expected a regular archive member: {path}.")
    stream = archive.extractfile(member)
    if stream is None:
        raise ValueError(f"Cannot read archive member: {path}.")
    with stream:
        return stream.read()


def paired_captures(
    pair: Record, item: Record, scene: Record, captured: Record
) -> tuple[Record, ...]:
    views = pair["view_ids"]
    if len(views) != len(item["images"]) or len(views) != len(set(views)):
        raise ValueError(
            "The pair must map every published image to a distinct camera."
        )
    if captured["case_id"] != pair["case_id"]:
        raise ValueError("The render receipt refers to a different case.")

    eligible = [c for c in captured["captures"] if c["private"] is False]
    cameras = {(c["variant"], c["view"]): c for c in eligible}
    if len(cameras) != len(eligible):
        raise ValueError("The render receipt contains duplicate camera IDs.")
    base = tuple(cameras["base", view] for view in views)
    twin = tuple(cameras["twin", view] for view in views)
    for original, left, right in zip(item["images"], base, twin, strict=True):
        if left["sha256"] != original["sha256"] or left["camera"] != right["camera"]:
            raise ValueError("The published image or camera differs across the pair.")

    for variant, captures in zip(VARIANTS, (base, twin), strict=True):
        core = scene["verification"]["originals"][variant]
        expected = [(image["view"], image["sha256"]) for image in core]
        required = {view for view, _ in expected}
        actual = [(c["view"], c["sha256"]) for c in captures if c["view"] in required]
        if not expected or expected != actual:
            raise ValueError(
                f"The {variant} packet must preserve the proved originals."
            )

    changed = {
        position
        for position, (left, right) in enumerate(zip(base, twin, strict=True), 1)
        if left["sha256"] != right["sha256"]
    }
    witnesses = set(pair["evidence_images"])
    if not witnesses or not witnesses <= changed:
        raise ValueError(
            "Each stated intervention witness must change across the pair."
        )
    return twin


def freeze_pair(
    archive: tarfile.TarFile, pair: Record, row: Record, stage: Path
) -> tuple[Record, Path, Record]:
    number = row["number"]
    if row["case_id"] != pair["case_id"]:
        raise ValueError(f"Primary case identity changed for {number:03d}.")

    name = f"{number:03d}"
    base_dir = stage / "public" / "base" / name
    twin_dir = stage / "public" / "twin" / name
    frozen = freeze_case(row, base_dir)
    item = read_json(base_dir / "item.json")
    proof = read_json(Path(row["proof"]))
    if proof["case_id"] != row["case_id"]:
        raise ValueError("The primary proof refers to another case.")

    scene_data = archive_bytes(archive, Path(pair["scene"]))
    scene = json.loads(scene_data)
    if (
        sha(scene_data) != proof["scene_sha256"]
        or scene["case_id"] != row["case_id"]
        or scene["question"] != item["question"]
        or list(scene["options"].items()) != list(item["options"].items())
    ):
        raise ValueError(
            "The proof scene does not bind the released question and options."
        )

    labels = proof["archived_answers"]
    if (
        any(
            not key or len(set(key)) != len(key) or set(key) - item["options"].keys()
            for key in labels.values()
        )
        or set(labels["base"]) == set(labels["twin"])
        or labels != scene["verification"]["archived_answers"]
    ):
        raise ValueError("The paired proof must support two different answer sets.")
    if item.get("answer_format", "single_choice") == "single_choice" and any(
        len(key) != 1 for key in labels.values()
    ):
        raise ValueError("Both worlds must use the released single-choice format.")
    check_verdicts(proof, proof["axioms"])

    pool = Path(pair["render_pool"])
    world = archive_bytes(archive, pool / "private/world.json")
    captured = archive_bytes(archive, pool / "private/captures.json")
    if (
        sha(world) != scene["verification"]["world_receipt_sha256"]
        or sha(captured) != pair["capture_sha256"]
    ):
        raise ValueError(
            "The paired render pool does not bind the frozen world and cameras."
        )
    twins = paired_captures(pair, item, scene, json.loads(captured))

    twin_dir.mkdir(parents=True)
    images = []
    for original, twin in zip(item["images"], twins, strict=True):
        data = archive_bytes(archive, pool / twin["path"])
        if sha(data) != twin["sha256"]:
            raise ValueError(f"Twin image changed: {twin['path']}.")
        (twin_dir / original["path"]).write_bytes(data)
        images.append({"path": original["path"], "sha256": twin["sha256"]})
    twin_item = item | {"images": images}
    if question_prompt(twin_item) != question_prompt(item):
        raise ValueError("The two solver prompts must be identical.")
    write_json(twin_dir / "item.json", twin_item)

    private = stage / "private" / name
    private.mkdir(parents=True)
    (private / "scene.json").write_bytes(scene_data)
    (private / "world.json").write_bytes(world)
    (private / "captures.json").write_bytes(captured)
    (private / "receipt.json").write_bytes(Path(row["proof"]).read_bytes())
    archived_proofs = Path(pair["proof_sources"])
    for path, digest in proof_files(proof).items():
        data = archive_bytes(archive, archived_proofs / path)
        if sha(data) != digest:
            raise ValueError(f"Archived proof source changed: {path}.")
        (private / path).write_bytes(data)

    record = {
        "number": number,
        "case_id": row["case_id"],
        "tier": row["tier_target"],
        "image_count": frozen["image_count"],
        "prompt_sha256": frozen["prompt_sha256"],
        "base_manifest_sha256": frozen["manifest_sha256"],
        "twin_manifest_sha256": sha((twin_dir / "item.json").read_bytes()),
        "proof_sha256": frozen["proof_sha256"],
        "answers": labels,
        "view_ids": pair["view_ids"],
        "evidence_images": pair["evidence_images"],
        "intervention_stage": pair["intervention_stage"],
        "intervention": pair["intervention"],
        "judgment": pair["judgment"],
    }
    return record, private, proof


def prepare(
    board: Path,
    archive_path: Path,
    cohort_path: Path,
    output: Path,
    lean: Path,
    jobs: int,
) -> None:
    cohort = read_json(cohort_path)
    board_data = board.read_bytes()
    if sha(board_data) != cohort["primary_board_sha256"]:
        raise ValueError(
            "The cohort was defined for a different primary release board."
        )
    rows = {row["number"]: row for row in json.loads(board_data)["cases"]}
    pairs = cohort["pairs"]
    if not pairs or len({pair["number"] for pair in pairs}) != len(pairs):
        raise ValueError("The cohort requires one pair per distinct released scene.")
    if output.exists():
        raise FileExistsError(f"Use a fresh output directory: {output}.")

    output.parent.mkdir(parents=True, exist_ok=True)
    output = output.resolve()
    with TemporaryDirectory(dir=output.parent) as directory:
        stage = Path(directory) / "study"
        with tarfile.open(archive_path, "r:") as archive:
            frozen = [
                freeze_pair(archive, pair, rows[pair["number"]], stage)
                for pair in pairs
            ]

        with ThreadPoolExecutor(max_workers=jobs) as executor:
            pending = [
                executor.submit(replay, lean, folder, proof)
                for _, folder, proof in frozen
            ]
            for result in pending:
                result.result()

        for arm in VARIANTS:
            cases = []
            for record, _, _ in frozen:
                number = record["number"]
                name = f"{number:03d}"
                cases.append(
                    {
                        "number": number,
                        "case_id": record["case_id"],
                        "tier_target": record["tier"],
                        "item": str(output / "public" / arm / name),
                        "manifest_sha256": record[f"{arm}_manifest_sha256"],
                        "proof": str(output / "private" / name / "receipt.json"),
                        "proof_sha256": record["proof_sha256"],
                        "proof_variant": arm,
                    }
                )
            write_json(stage / "private" / f"{arm}-board.json", {"cases": cases})

        write_json(
            stage / "private" / "pairs.json",
            {
                "primary_board_sha256": sha(board_data),
                "cohort_sha256": sha(cohort_path.read_bytes()),
                "lean_replayed": len(frozen),
                "pairs": [record for record, _, _ in frozen],
            },
        )
        stage.rename(output)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("board", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--cohort", type=Path, default=COHORT)
    parser.add_argument("--lean", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    prepare(
        args.board,
        args.archive,
        args.cohort,
        args.output,
        args.lean.resolve(strict=True),
        args.jobs,
    )


if __name__ == "__main__":
    main()
