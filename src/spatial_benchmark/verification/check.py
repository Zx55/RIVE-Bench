"""Freeze source evidence and kernel-check a selected scene."""

import argparse
from pathlib import Path
from shutil import copy2
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.emit import emit
from spatial_benchmark.verification.lean.runner import run_lean
from spatial_benchmark.verification.evidence.prepare import prepare
from spatial_benchmark.verification.recipes import recipe


def source_results(case: str, checked: dict[str, list[str]]) -> dict[str, str]:
    prefix = recipe(case).prefix
    outcomes = {}
    for variant in VARIANTS:
        name = f"{prefix}_{variant}"
        if f"{name}_gt" not in checked:
            raise ValueError(f"Missing checked world theorem for {variant}.")
        if f"{name}_source" in checked:
            result = "conditional"
        elif f"{name}_source_horizontal" in checked:
            result = "horizontal_only"
        elif f"{name}_source_ambiguous" in checked:
            result = "ambiguous_in_declared_model"
        else:
            result = "unverified"
        outcomes[variant] = result
    return outcomes


def check(scene_path: Path, source: Path, lean: Path, output: Path) -> dict[str, Any]:
    scene_path, output = scene_path.resolve(), output.resolve()
    if output.is_dir() and any(output.iterdir()):
        raise ValueError("Use a fresh output directory for each verification.")
    scene = read_json(scene_path)
    if scene != prepare(scene, source):
        raise ValueError("The frozen evidence or archived label receipt changed.")
    output.mkdir(parents=True, exist_ok=True)
    digest = sha(scene_path.read_bytes())
    instance = output / "Instance.lean"
    instance.write_text(emit(scene, digest))
    proof = run_lean(lean, output, recipe(scene["case_id"]).lean_sources)
    receipt = {
        "case_id": scene["case_id"],
        "scene_sha256": digest,
        "instance_sha256": sha(instance.read_bytes()),
        "library_sha256": sha((output / "SpatialProofs.lean").read_bytes()),
        "archived_answers": scene["verification"]["archived_answers"],
        "world_scope": "authored geometric abstraction",
        "geometry_receipt_checks": scene["verification"]["geometry_receipt_checks"],
        "source_results": source_results(scene["case_id"], proof["axioms"]),
        "source": scene["verification"]["source"],
        **proof,
    }
    write_json(output / "receipt.json", receipt)
    return receipt


def freeze_scene(config: Path, source: Path, output: Path) -> None:
    scene = prepare(read_json(config), source)
    output.parent.mkdir(parents=True, exist_ok=True)
    write_json(output, scene)


def verify_run(config: Path, source: Path, lean: Path, output: Path) -> dict[str, Any]:
    """Create a reusable authoring receipt from an already selected source packet."""
    output = output.resolve()
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        raise FileExistsError(f"Use a fresh verification directory: {output}")

    scene = output / "scene.json"
    freeze_scene(config, source, scene)
    copy2(config, output / "config.json")
    return check(scene, source, lean, output / "proofs")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    freeze = commands.add_parser("prepare", help="Bind archived original observations.")
    freeze.add_argument("config", type=Path)
    freeze.add_argument("source", type=Path)
    freeze.add_argument("output", type=Path)
    validate = commands.add_parser("check", help="Check the frozen proofs.")
    validate.add_argument("scene", type=Path)
    validate.add_argument("source", type=Path)
    validate.add_argument("output", type=Path)
    validate.add_argument("--lean", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "prepare":
        freeze_scene(args.config, args.source, args.output)
    else:
        receipt = check(args.scene, args.source, args.lean, args.output)
        print(f"{receipt['case_id']}: {len(receipt['axioms'])} checked theorems")


if __name__ == "__main__":
    main()
