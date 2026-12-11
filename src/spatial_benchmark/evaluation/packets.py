"""Read immutable public packets and check their private scoring receipts."""

import json
from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.evaluation.prompt import question_prompt


def freeze_case(row: dict[str, Any], destination: Path) -> dict[str, Any]:
    source = Path(row["item"])
    manifest = (source / "item.json").read_bytes()
    if sha(manifest) != row["manifest_sha256"]:
        raise ValueError(f"Public manifest changed for case {row['number']}.")

    item = json.loads(manifest)
    if set(item["options"]) != set("ABCD") or item.get(
        "answer_format", "single_choice"
    ) not in {"single_choice", "multiple_select"}:
        raise ValueError(f"Unsupported answer schema for case {row['number']}.")

    proof = Path(row["proof"]).resolve()
    proof_digest = sha(proof.read_bytes())
    if row.get("proof_sha256", proof_digest) != proof_digest:
        raise ValueError(f"Proof changed before freeze for case {row['number']}.")
    variant = row.get("proof_variant", "base")
    if variant not in VARIANTS:
        raise ValueError(f"Unsupported proof variant for case {row['number']}.")

    destination.mkdir(parents=True)
    (destination / "item.json").write_bytes(manifest)
    for record in item["images"]:
        name = Path(record["path"])
        if name.name != record["path"]:
            raise ValueError(f"Expected a flat public image filename: {name}")
        pixels = (source / name).read_bytes()
        if sha(pixels) != record["sha256"]:
            raise ValueError(f"Original image changed: {source / name}")
        (destination / name).write_bytes(pixels)

    return {
        "number": row["number"],
        "case_id": row["case_id"],
        "tier": row["tier_target"],
        "manifest_sha256": sha(manifest),
        "image_count": len(item["images"]),
        "prompt_sha256": sha(question_prompt(item).encode()),
        "proof": str(proof),
        "proof_sha256": proof_digest,
    } | ({"proof_variant": variant} if variant != "base" else {})


def case_input(output: Path, row: dict[str, Any]) -> tuple[Path, dict[str, Any], str]:
    root = output / "inputs" / f"{row['number']:03d}"
    data = (root / "item.json").read_bytes()
    item = json.loads(data)
    prompt = question_prompt(item)
    if (
        sha(data) != row["manifest_sha256"]
        or sha(prompt.encode()) != row["prompt_sha256"]
    ):
        raise ValueError(f"Frozen input or prompt changed for case {row['number']}.")
    return root, item, prompt


def gold(row: dict[str, Any]) -> str:
    proof = Path(row["proof"]).read_bytes()
    if sha(proof) != row["proof_sha256"]:
        raise ValueError(f"Proof changed for case {row['number']}.")
    receipt = json.loads(proof)
    variant = row.get("proof_variant", "base")
    if (
        variant not in VARIANTS
        or receipt["case_id"] != row["case_id"]
        or receipt["source_results"][variant] != "conditional"
    ):
        raise ValueError(f"No checked source label for case {row['number']}.")
    return receipt["archived_answers"][variant]
