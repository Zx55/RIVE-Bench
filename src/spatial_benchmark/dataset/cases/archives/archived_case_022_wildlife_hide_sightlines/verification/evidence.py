"""Freeze independent native pixel observations and compare each physical intervention."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.layout import (
    EXPECTED,
    JOIN_Y,
    LEVEL_Z,
    capture_state,
)
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.verification.marks import (
    native_marks,
)
from spatial_benchmark.dataset.cases.archives.archived_case_022_wildlife_hide_sightlines.verification.projective import (
    source_readout,
)

RADIUS = 4
NEAR_TRIM_EXTRA = 6


def differences(base: Path, changed: Path) -> Record:
    with Image.open(base) as first, Image.open(changed) as second:
        a = np.asarray(first.convert("RGB"), dtype=np.int16)
        b = np.asarray(second.convert("RGB"), dtype=np.int16)
    if a.shape != b.shape:
        raise ValueError("Matched camera frames have different native geometry.")
    delta = np.max(np.abs(a - b), axis=2)
    return {
        "differing_pixels": int(np.count_nonzero(delta)),
        "pixels_over_8": int(np.count_nonzero(delta > 8)),
        "max_channel_difference": int(delta.max()),
        "mean_max_channel_difference": round(float(delta.mean()), 7),
    }


def measurements(root: Path, native: Record) -> Record:
    worlds = {name: {} for name in EXPECTED}
    for row in native["captures"]:
        role, world = capture_state(row["variant"], row["view"])
        path = root / row["path"]
        if sha(path.read_bytes()) != row["sha256"]:
            raise ValueError("An observation lacks a matching native PNG hash.")
        guide = row["findings"]["marks"]
        actual = native_marks(path, role, guide)
        # Render projections are checked separately for correspondence. They do
        # not give the marked coordinates to the source-only reconstruction.
        for key, selected in actual.items():
            allowance = RADIUS + (NEAR_TRIM_EXTRA if key.startswith("near.") else 0)
            if key.startswith("face."):
                observed_delta = abs(selected[1] - guide[key]["xy_px"][1])
            elif key == "deck":
                observed_delta = abs(selected[1] - guide[key]["xy_px"][1])
            else:
                observed_delta = max(
                    abs(a - b)
                    for a, b in zip(selected, guide[key]["xy_px"], strict=True)
                )
            if observed_delta > allowance:
                raise ValueError(
                    f"{path}: native pick for {key} differs from the physical mark by {observed_delta:.2f}px."
                )
        worlds[world.name][str(role)] = {
            "path": row["path"],
            "sha256": row["sha256"],
            "marks": {name: list(uv) for name, uv in actual.items()},
        }
    return {
        "radius_px": RADIUS,
        "near_trim_extra_px": NEAR_TRIM_EXTRA,
        "captures": worlds,
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    observations = root / "observations.json"
    frozen = read_json(observations)
    current = measurements(root, world)
    if frozen != current:
        raise ValueError(
            "The archived independent native picks differ from the decoded images."
        )
    images = frozen["captures"]
    readouts = {}
    alternatives = {}
    for name, expected in EXPECTED.items():
        palette = images["base"] | images[name]
        estimates = {
            str(radius): source_readout(palette, radius, NEAR_TRIM_EXTRA)
            for radius in (RADIUS - 1, RADIUS, RADIUS + 1)
        }
        strongest = estimates[str(RADIUS)]
        if strongest["answer"] != expected:
            raise ValueError(
                f"Original RGB and exact choices disagree for {name}: {strongest['answer']}."
            )
        x, y, z = layout["worlds"][name]["target"]
        truth = x, y - JOIN_Y, z - LEVEL_Z
        if not all(
            a <= t <= b
            for (a, b), t in zip(
                strongest["target_x_y_from_rail_ties_z_from_rail_level_m"],
                truth,
                strict=True,
            )
        ):
            raise ValueError(
                "The independently reconstructed source region misses the authored bead."
            )
        readouts[name] = {"primary": strongest, "stress": estimates[str(RADIUS + 1)]}
        if name == "base":
            continue
        changed = name.partition("without-")[2]
        passed = {}
        for role in map(str, range(1, 8)):
            original, override = images["base"][role], palette[role]
            same = original["sha256"] == override["sha256"]
            report = {"raw_capture_repeated": role in images[name], "same_file": same}
            if not same:
                report |= differences(root / original["path"], root / override["path"])
            if role != changed:
                delta = max(
                    abs(a - b)
                    for feature, axes in original["marks"].items()
                    for a, b in zip(axes, override["marks"][feature], strict=True)
                )
                if delta > 2:
                    raise ValueError(
                        f"A retained measured cue changes in {name}, Image {role}: {delta}px."
                    )
                report["max_pick_delta_px"] = delta
            elif same or report["pixels_over_8"] < 600:
                raise ValueError(
                    "The omitted role does not demonstrably encode its changed geometry."
                )
            passed[role] = report
        alternatives[name] = {
            "changed_role": int(changed),
            "checked_answer": expected,
            "matched_images": passed,
        }
    return {
        "observations_sha256": sha(observations.read_bytes()),
        "radius_px": RADIUS,
        "near_trim_extra_px": NEAR_TRIM_EXTRA,
        "readouts": readouts,
        "necessity": alternatives,
    }
