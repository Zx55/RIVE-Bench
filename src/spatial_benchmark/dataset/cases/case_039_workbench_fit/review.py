"""Matched RGB intervention review for the workbench case."""

import numpy as np
from PIL import Image
from scipy.ndimage import label

from spatial_benchmark.dataset.artifacts import read_json, write_json
from spatial_benchmark.dataset.authoring.spec import (
    CaseDefinition,
    PoolAudit,
    PoolReview,
)
from spatial_benchmark.dataset.cases.case_039_workbench_fit.layout import SIDE_VIEW


def review_pool(_case: CaseDefinition, review: PoolReview) -> PoolAudit:
    if review.observations is not None:
        raise ValueError(
            "This audit uses its rendered camera pool, without external observations."
        )
    path = review.root
    originals = review.originals
    differences = []
    for base, twin in zip(originals["base"], originals["twin"], strict=True):
        with (
            Image.open(path / base["path"]) as before,
            Image.open(path / twin["path"]) as after,
        ):
            change = np.abs(
                np.asarray(before.convert("RGB"), dtype=np.int16)
                - np.asarray(after.convert("RGB"), dtype=np.int16)
            )
        changed = np.max(change, axis=2) > 10
        components, _ = label(changed)
        sizes = np.bincount(components.ravel())[1:]
        differences.append(
            {
                "view": base["view"],
                "pixels_above_10": int(changed.sum()),
                "largest_region_above_10": int(max(sizes, default=0)),
                "max_channel_delta": int(change.max()),
            }
        )

    truth = read_json(path / "private/world.json")
    stable = all(
        item["pixels_above_10"] <= 60 and item["largest_region_above_10"] <= 12
        for item in differences[:2]
    )
    side = next(item for item in differences if item["view"] == SIDE_VIEW)
    changed_key_view = side["largest_region_above_10"] >= 50
    labels = {variant: value["answer"] for variant, value in truth.items()}
    opposite = set(labels.values()) == {"A", "B"}
    admitted = stable and changed_key_view and opposite
    verdict = {
        "opposite_geometric_labels": opposite,
        "world_answers": labels,
        "omitted_view": SIDE_VIEW,
        "diagnostic_views": [3],
        "evidence_removed_answer": None,
        "retained_views_pass_pixel_check": stable,
        "decisive_view_contains_intervention": changed_key_view,
        "pixel_comparisons": differences,
    }
    write_json(path / "private/automatic-review.json", verdict)
    return PoolAudit(
        fields={"evidence_removed": originals["base"][:2]},
        verdict=verdict,
        admitted=admitted,
        selected_views={variant: [1, 2, SIDE_VIEW] for variant in originals},
    )
