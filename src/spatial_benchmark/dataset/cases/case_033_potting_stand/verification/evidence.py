"""Bind native camera receipts and visible contour evidence for all completions."""

from math import hypot
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_033_potting_stand.layout import OPTS
from spatial_benchmark.dataset.cases.case_033_potting_stand.verification.marks import (
    Mark,
    record,
    rgb,
    source_marks,
)
from spatial_benchmark.dataset.cases.case_033_potting_stand.verification.measure import (
    transfer,
)
from spatial_benchmark.dataset.packets.originals import original_images

PAD = 8
NATIVE_RESOLUTION = (1280, 1000)
STATES = ("base", "turned", "clasp_shift")
PATH_KEYS = {
    "base": (("base", 1), ("base", 2)),
    "turned": (("twin", 1), ("twin", 2)),
    "clasp_shift": (("base", 21), ("base", 22)),
}


def at_film(uv: list[float], size: list[int]) -> tuple[float, float]:
    return uv[0] * size[0] - 0.5, (1 - uv[1]) * size[1] - 0.5


def projection_agreement(
    table_capture: Record,
    underside_capture: Record,
    traces: list[Mark],
    feet: list[Mark],
    clasp: Mark,
    vessels: dict[str, Mark],
) -> float:
    table_size = table_capture["shape_wh"]
    stand_size = underside_capture["shape_wh"]
    table_truth = sorted(
        at_film(w["center_film_xy_unit"], table_size)
        for w in table_capture["table_contact_rays"]
    )
    stand_truth = sorted(
        at_film(w["center_film_xy_unit"], stand_size)
        for w in underside_capture["underside_contact_rays"]
    )
    clasp_truth = at_film(
        underside_capture["hanging_ring_rays"]["center_film_xy_unit"], stand_size
    )
    pot_truth = [
        at_film(table_capture["pot_center_film_xy"][letter], table_size)
        for letter in OPTS
    ]
    observed = [mark.center for mark in (*traces, *feet, clasp, *vessels.values())]
    truth = [*table_truth, *stand_truth, clasp_truth, *pot_truth]
    errors = [
        hypot(float(obs[0]) - x, float(obs[1]) - y)
        for obs, (x, y) in zip(observed, truth, strict=True)
    ]
    if max(errors) > 2.25:
        raise ValueError(
            "A reviewed image circle disagrees with the physical capture receipt."
        )
    return max(errors)


def compare_control(paths: tuple[Path, Path], *, retained: bool) -> Record:
    a, b = paths
    delta = np.abs(rgb(a) - rgb(b))
    changed = int((delta.max(axis=2) > 0).sum())
    if retained != (changed == 0):
        raise ValueError(
            "An omission control changed its retained image or failed to intervene."
        )
    return {
        "mean_absolute_rgb_channel_difference": float(delta.mean()),
        "max_absolute_rgb_channel_difference": float(delta.max()),
        "changed_pixels": changed,
        "pixels_with_difference_above_eight": int((delta.max(axis=2) > 8).sum()),
        "retained_pixels_identical": changed == 0,
        "same_png_bytes": sha(a.read_bytes()) == sha(b.read_bytes()),
    }


def source(root: Path, _layout: Record, world: Record) -> Record:
    originals = original_images(root)
    if {
        variant: [entry["view"] for entry in images]
        for variant, images in originals.items()
    } != {"base": [1, 2], "twin": [1, 2]}:
        raise ValueError(
            "Both candidates require the native tabletop and underside in that order."
        )
    observed_rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    found = {}

    # Measure the photos before consulting their physical camera and world check results.
    for state, keys in PATH_KEYS.items():
        archives = [observed_rows[key] for key in keys]
        table, underside = paths = tuple(root / archive["path"] for archive in archives)
        for path, archive in zip(paths, archives, strict=True):
            if sha(path.read_bytes()) != archive["sha256"]:
                raise ValueError(
                    f"The source or control changed after rendering: {path}"
                )
        rings, feet, clasp, pots = source_marks(table, underside, state)
        independent = {
            str(pad): transfer(
                [mark.center for mark in rings],
                [mark.center for mark in feet],
                clasp.center,
                {letter: mark.center for letter, mark in pots.items()},
                (
                    [2 * mark.radius for mark in rings],
                    [2 * mark.radius for mark in feet],
                ),
                pad,
            )
            for pad in (3, 6, PAD)
        }
        if any(
            data["answer"] != world["answers"][state] for data in independent.values()
        ):
            raise ValueError(f"The source and world outcomes disagree for {state}.")
        agreement = projection_agreement(
            *(archive["findings"] for archive in archives), rings, feet, clasp, pots
        )
        found[state] = {
            "image_hashes": [archive["sha256"] for archive in archives],
            "views": [archive["view"] for archive in archives],
            "rgb_marks": {
                "wet_rims": [record(mark) for mark in rings],
                "rubber_rims": [record(mark) for mark in feet],
                "hanging_ring": record(clasp),
                "pot_drain_openings": {
                    letter: record(mark) for letter, mark in pots.items()
                },
            },
            "max_native_center_agreement_px": round(agreement, 6),
            "reading": independent[str(PAD)],
            "tolerance_probes_px": {
                pad: data["min_winner_gap_px"] for pad, data in independent.items()
            },
        }

    base1, base2 = [root / observed_rows[key]["path"] for key in PATH_KEYS["base"]]
    turned1, turned2 = [
        root / observed_rows[key]["path"] for key in PATH_KEYS["turned"]
    ]
    clasp1, clasp2 = [
        root / observed_rows[key]["path"] for key in PATH_KEYS["clasp_shift"]
    ]
    controls = {
        "omit_table": {
            "physical_state": "turned",
            "answer": found["turned"]["reading"]["answer"],
            "retained": compare_control((base2, turned2), retained=True),
            "changed": compare_control((base1, turned1), retained=False),
        },
        "omit_underside": {
            "physical_state": "clasp_shift",
            "answer": found["clasp_shift"]["reading"]["answer"],
            "retained": compare_control((base1, clasp1), retained=True),
            "changed": compare_control((base2, clasp2), retained=False),
        },
    }
    if any(
        c["answer"] == found["base"]["reading"]["answer"] for c in controls.values()
    ):
        raise ValueError(
            "An omission does not leave an answer-changing feasible world."
        )

    return {
        "status": "conditional",
        "observational_premises": [
            "The three complete wet annuli came from the three feet of the same rigid stand.",
            "Both image planes are axial and use isotropic orthographic projections.",
            "The circular drainage openings identify the horizontal centers of the four pots.",
            "The bounds include independent landmark-center displacements on both image axes.",
        ],
        "readings": found,
        "preferred_uncertainty_px": PAD,
        "minimality_controls": controls,
    }
