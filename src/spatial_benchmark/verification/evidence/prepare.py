"""Bind selected originals, renderer receipts, and proof premises to a scene."""

from pathlib import Path
from typing import Any

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.packets.originals import check_images, original_images
from spatial_benchmark.verification.recipes import recipe


def prepare(scene: dict[str, Any], root: Path) -> dict[str, Any]:
    verifier = recipe(scene["case_id"])
    if scene["schema_version"] != 1 or scene["proof"]["query"] != verifier.query:
        raise ValueError("Unsupported scene schema or query.")

    manifest_path = root / "inputs.json"
    manifest = read_json(manifest_path)
    if (
        manifest["question"] != scene["question"]
        or manifest.get("choices", manifest.get("options")) != scene["options"]
    ):
        raise ValueError("The archived question or choices differ from the scene.")

    images = original_images(root)
    check_images(root, images)
    world_path = root / "private/world.json"
    world = read_json(world_path)
    geometry = scene["geometry"]
    asset_receipt = root / "private/assets.json"
    asset_hash = (
        {"asset_receipt_sha256": sha(asset_receipt.read_bytes())}
        if asset_receipt.is_file()
        else {}
    )
    return scene | {
        "verification": {
            "originals": images,
            "inputs_sha256": sha(manifest_path.read_bytes()),
            "world_receipt_sha256": sha(world_path.read_bytes()),
            **asset_hash,
            "archived_answers": verifier.labels(world),
            "geometry_receipt_checks": verifier.check_geometry(geometry, world),
            "source": verifier.source(root, geometry, world),
        }
    }
