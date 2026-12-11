"""Compare the benchmark originals to physical omissions and mirror covers."""

from argparse import ArgumentParser
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.layout import (
    COVER_BLUE,
    COVER_BRASS,
    ORIGINALS,
    WORLDS,
    answer,
)
from spatial_benchmark.dataset.cases.case_003_two_mirror_inspection.verification.evidence import (
    red_region,
)


def image(root: Path, capture: Record) -> np.ndarray:
    path = root / capture["path"]
    if sha(path.read_bytes()) != capture["sha256"]:
        raise ValueError(f"Capture escaped its render receipt: {path}")
    with Image.open(path) as data:
        return np.asarray(data.convert("RGB"), dtype=np.int16)


def difference(first: np.ndarray, second: np.ndarray) -> Record:
    diff = np.max(np.abs(first - second), axis=2)
    ys, xs = np.where(diff >= 10)
    return {
        "decoded_rgb_exact": not bool(diff.any()),
        "max_channel_delta": int(diff.max()),
        "mean_max_channel_delta": float(diff.mean()),
        "pixels_delta_at_least_10": len(xs),
        "pixels_delta_at_least_20": int(np.count_nonzero(diff >= 20)),
        "pixels_delta_at_least_10_box": (
            list(map(int, (xs.min(), ys.min(), xs.max(), ys.max()))) if len(xs) else []
        ),
    }


def disk_center(first: np.ndarray, second: np.ndarray) -> Record:
    points = []
    for pixels in (first, second):
        y, x = np.where(red_region(pixels))
        if not x.size:
            raise ValueError("The matched two-mirror world lost its target reflection.")
        points.append((float(x.mean()), float(y.mean()), len(x)))
    return {
        "base_center_and_area": points[0],
        "alternative_center_and_area": points[1],
        "center_displacement_px": float(
            np.hypot(points[0][0] - points[1][0], points[0][1] - points[1][1])
        ),
    }


def audit(root: Path) -> Record:
    world_path = root / "private/world.json"
    world = read_json(world_path)
    entries = {(row["variant"], row["view"]): row for row in world["captures"]}
    base = {role: image(root, entries["base", role]) for role in ORIGINALS}
    cases = {}
    for missing in ORIGINALS:
        altered_answer = answer(WORLDS[f"omit-{missing}"])
        rows = {}
        for role in ORIGINALS:
            capture = entries["base", 6 * missing + role]
            pixels = image(root, capture)
            diff = difference(base[role], pixels)
            diff["capture_sha256"] = capture["sha256"]
            if missing == role:
                if diff["pixels_delta_at_least_10"] < 4000 or altered_answer == answer(
                    WORLDS["base"]
                ):
                    raise ValueError(
                        f"Image {missing} did not carry distinctive answer evidence."
                    )
            else:
                if role == 1:
                    shift = disk_center(base[role], pixels)
                    diff["disk_stability"] = shift
                    if (
                        diff["pixels_delta_at_least_10"] > 250
                        or shift["center_displacement_px"] > 0.20
                    ):
                        raise ValueError(
                            f"Missing Image {missing} affects the optical shape."
                        )
                elif (
                    diff["mean_max_channel_delta"] > 0.20
                    or diff["pixels_delta_at_least_10"] > 180
                ):
                    raise ValueError(
                        f"Missing Image {missing} leaks into retained Image {role}: {diff}."
                    )
            rows[str(role)] = diff
        cases[str(missing)] = {
            "changed_world_answer": altered_answer,
            "capture_comparisons": rows,
        }
    interventions = {}
    for view, label in ((COVER_BRASS, "Brass"), (COVER_BLUE, "Blue")):
        row = entries["base", view]
        count = int(red_region(image(root, row)).sum())
        if count:
            raise ValueError(f"The red return survived an opaque {label} cover.")
        interventions[label] = {
            "capture_sha256": row["sha256"],
            "ordered_path": row["findings"]["visible"]["path"],
            "red_pixel_count": count,
        }

    return {
        "world_receipt_sha256": sha(world_path.read_bytes()),
        "base_original_sha256": {
            str(role): entries["base", role]["sha256"] for role in ORIGINALS
        },
        "base_answer": answer(WORLDS["base"]),
        "omissions": cases,
        "independent_opaque_covers": interventions,
    }


def main() -> None:
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("render_pool", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    write_json(args.receipt, audit(args.render_pool))


if __name__ == "__main__":
    main()
