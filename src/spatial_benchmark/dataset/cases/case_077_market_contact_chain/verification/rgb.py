"""Decode tray ownership, rear contact strips and the two paving contacts."""

from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images

from ..layout import CORE

TRAY_COLUMNS = (143, 520, 922, 1308)
REAR_COLUMNS = (1238, 900, 560, 221)
TRAY_ROW = 393
GAP_ROW = 359


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as frame:
        return np.array(frame.convert("RGB"), dtype=np.int16)


def averaged(frame: np.ndarray, x: int, y: int, margin: int = 4) -> np.ndarray:
    return frame[y - margin : y + margin + 1, x - margin : x + margin + 1].mean(
        axis=(0, 1)
    )


def read_trays(frame: np.ndarray) -> list[str]:
    registered = []
    for x in TRAY_COLUMNS:
        red, green, blue = averaged(frame, x, TRAY_ROW, 10)
        if green > red + 14 and green > blue + 12:
            label = "A"
        elif blue > red + 22 and blue > green + 17:
            label = "B"
        elif red > blue + 32 and green > blue + 20:
            label = "C"
        elif red > green + 13 and blue > green + 14:
            label = "D"
        else:
            raise ValueError(
                f"No unique tray color at native column {x}: {red}, {green}, {blue}."
            )
        registered.append(label)
    if len(set(registered)) != 4:
        raise ValueError(
            "The four colored trays do not identify four distinct runners."
        )
    return registered


def read_gap(frame: np.ndarray, x: int) -> bool:
    red, green, blue = averaged(frame, x, GAP_ROW, 6)
    # The fixed red rail is visible only through the downward clearance strip.
    air = red > green + 31 and red > blue + 29
    appears_occupied = max(red, green, blue) - min(red, green, blue) < 35
    if not air and not appears_occupied:
        raise ValueError(f"Rear pad contact is not readable beneath the cap at {x}.")
    return not air


def footing(frame: np.ndarray, foot: Record, index: int) -> bool:
    x, y = map(round, foot["sample"]["pixel"])
    presence = foot["sample"]["object"] or ""
    if not foot["sample"]["in_frame"]:
        raise ValueError("The footing border is outside the native original.")
    native_gap = foot["paving"][1] - foot["lower"][1]
    patch = averaged(frame, x, y, 5)
    if index == 0:
        due = presence.startswith("Ledger feet") and native_gap < 2
        if not due or patch.mean() > 83:
            raise ValueError(
                "The dark footing does not have a readable paving contact."
            )
        return True
    if native_gap < 31 or presence.startswith("Ledger feet") or patch.mean() < 55:
        raise ValueError(
            "The open air beneath the pale footing is not resolved by the original."
        )
    return False


def source(root: Path, layout: Record, world: Record) -> Record:
    annotations = read_json(root / "observations.json")
    if annotations["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("Bind the audited cap and contact marks to the selected RGBs.")
    records = {(c["variant"], c["view"]): c for c in world["captures"]}
    result = {}
    for variant, originals in original_images(root).items():
        if [row["view"] for row in originals] != list(CORE):
            raise ValueError(
                "Keep the tray mapping, bearing strips and paving view in order."
            )
        photos = {row["view"]: rgb(image_path(root, row["path"])) for row in originals}
        labels = read_trays(photos[1])
        contacts = [read_gap(photos[2], column) for column in REAR_COLUMNS]
        feet = [
            footing(photos[3], foot, index)
            for index, foot in enumerate(records[variant, 3]["feet"])
        ]
        read = layout["states"][variant]
        if (
            labels != read["trays"]
            or contacts
            != [row["top_mm"] == read["runner_bottom_mm"] for row in read["pad_rows"]]
            or feet != [height == 0 for height in read["foot_gap_mm"]]
        ):
            raise ValueError(
                "The photographed assignments and gaps conflict with the evaluated positions."
            )
        passed = "".join(
            sorted(
                labels[slot]
                for slot, supported in enumerate(contacts)
                if supported and feet[slot // 2]
            )
        )
        result[variant] = {
            "trays": labels,
            "contacts": contacts,
            "feet": feet,
            "answer": passed,
            "gap_columns": list(REAR_COLUMNS),
        }
    return {"annotations": annotations, "variants": result}


def annotations(path: Path) -> Record:
    return {
        "inputs_sha256": sha(path.read_bytes()),
        "binding": "The matching front and rear caps are double copper fasteners, three dark fasteners on silver, a single dark fastener on brass, and two offset fasteners on copper. The rear photograph reverses this order.",
        "bearing": "The red trestle appears across the uncapped air strip where a pad falls short of its runner. The center two pad faces continue flush up to their runners and cover that strip.",
        "footing": "The dark upright's cleat meets the paving seam, while the pale cleat ends above a separately visible air and paving interval. The lateral hanger is fixed into a side face and does not lie beneath the ledger.",
    }
