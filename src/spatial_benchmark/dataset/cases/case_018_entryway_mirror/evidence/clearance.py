"""Read the visible vertical opening from annotated original images."""

from pathlib import Path
from typing import Any

import numpy as np
from PIL import Image

from spatial_benchmark.verification.evidence.metrology import TileCamera, ground_map


def visible_clearance(root: Path, observations: dict[str, Any]) -> dict[str, Any]:
    vertical = observations["vertical"]
    results = {}
    for role, mark in vertical["sections"].items():
        with Image.open(root / mark["image"]) as image:
            center = (image.width / 2, image.height / 2)
        floor, _ = ground_map(observations["floor_views"][role]["grid"])
        camera = TileCamera.from_floor(
            np.diag([1000, 1000, 1]) @ np.linalg.inv(floor), center
        )
        height, residual = camera.rise(mark["foot"], mark["clear_to"])
        if residual > 4 or height <= 0:
            raise ValueError(
                f"{role}: the annotation is not a supported vertical segment."
            )
        results[role] = {"height_tiles": height, "reprojection_error_px": residual}
    return {
        "clear_vertical_band_tiles": [
            vertical["above_sill_tiles"],
            min(record["height_tiles"] for record in results.values())
            - vertical["top_allowance_tiles"],
        ],
        "sections": results,
        **({"lintel_observed": True} if vertical.get("lintel_observed") else {}),
        "assumptions": vertical["assumptions"],
        "route_review": vertical["route_review"],
    }
