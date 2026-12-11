"""Review badge binding and the purely visual counterfactual."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, write_json
from spatial_benchmark.dataset.authoring.spec import PoolAudit, PoolReview, Record

BADGE_VIEW = 1
FOOTPRINT_VIEW = 2


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"), dtype=np.int16)


def audit(review: PoolReview) -> PoolAudit:
    private = review.root / "private"
    captures = read_json(private / "captures.json")["captures"]
    world = read_json(private / "world.json")
    observations = {
        (row["variant"], row["view"]): row["findings"]
        for row in captures
        if not row["private"]
    }

    comparisons: list[Record] = []
    for base, twin in zip(
        review.originals["base"], review.originals["twin"], strict=True
    ):
        view = base["view"]
        delta = np.abs(
            rgb(review.root / base["path"]) - rgb(review.root / twin["path"])
        )
        comparisons.append(
            {
                "view": view,
                "max_channel_delta": int(delta.max()),
                "changed_pixels_above_nine": int((delta.max(axis=2) > 9).sum()),
            }
        )
    changes = [row["view"] for row in comparisons if row["max_channel_delta"]]

    cart_ids = {cart["id"] for cart in world["authored_layout"]["carts"]}
    badges = {f"{cart}-badge" for cart in cart_ids}
    badge_faces_readable = all(
        set(observations[variant, BADGE_VIEW]["badge_witnesses"]) == badges
        for variant in ("base", "twin")
    )
    handle_anchors = {
        view: [
            item
            for item in observations["base", view]["handle_face_witnesses"]
            if item.endswith(("loop-top", "bar-top"))
        ]
        for view in (BADGE_VIEW, FOOTPRINT_VIEW)
    }
    handles_shared = all(
        len(anchors) == len(cart_ids) for anchors in handle_anchors.values()
    )
    verdict = {
        "only_badge_image_changes": changes == [BADGE_VIEW],
        "both_badges_visible": badge_faces_readable,
        "both_handles_visible_in_badge_and_footprint_views": handles_shared,
    }
    write_json(
        private / "corridor-review.json",
        verdict
        | {
            "pixel_comparisons": comparisons,
            "handle_anchors": handle_anchors,
            "route_verdicts": world["route_verdicts"],
        },
    )
    return PoolAudit(verdict=verdict, admitted=all(verdict.values()))
