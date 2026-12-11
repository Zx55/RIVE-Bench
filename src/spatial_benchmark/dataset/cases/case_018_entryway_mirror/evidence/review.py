"""Audit the entryway from RGB correspondences and separate scene truth."""

import argparse
import json
from itertools import product
from pathlib import Path
from shutil import copyfile
from typing import Any

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.authoring.spec import PoolAudit, PoolReview
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.evidence.route import (
    measure,
)
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.case import (
    CASE,
    VIEWS,
)

from spatial_benchmark.verification.evidence.metrology import ground_map, on_floor


def sightline(
    foot: np.ndarray,
    mat: np.ndarray,
    opening: np.ndarray,
    uncertainty: dict[str, float],
) -> dict[str, Any]:
    sx, sy = mat
    tx, ty = foot
    left, right = np.sort(opening[:, 0])
    plane = float(opening[:, 1].mean())
    ranges = (
        (sx, uncertainty["mat_x"]),
        (sy, uncertainty["mat_y"]),
        (tx, uncertainty["target_x"]),
        (ty, uncertainty["target_y"]),
        (plane, uncertainty["wall_y"]),
    )
    offsets = [
        tuple(center + sign * radius for sign in (-1, 1)) for center, radius in ranges
    ]
    crossings = [
        mx + (gx - mx) * (wy - my) / (gy - my)
        for mx, my, gx, gy, wy in product(*offsets)
    ]
    low, high = min(crossings), max(crossings)
    jamb = uncertainty["jamb_x"]
    if left + jamb < low <= high < right - jamb:
        answer = "A"
    elif high < left - jamb or low > right + jamb:
        answer = "B"
    else:
        raise ValueError(
            "The image-space uncertainty crosses a jamb; visibility is unresolved."
        )
    return {"answer": answer, "wall_crossing_tiles": [float(low), float(high)]}


def source_witness(observations: dict[str, Any]) -> dict[str, Any]:
    views = observations["floor_views"]
    maps = {name: ground_map(view["grid"]) for name, view in views.items()}
    residuals = {name: residual for name, (_, residual) in maps.items()}
    if max(residuals.values()) > 0.1:
        raise ValueError(f"Floor grid fit exceeds 0.1 tile: {residuals}")

    def read(view: str, role: str) -> np.ndarray:
        return on_floor(np.asarray(views[view][role]), maps[view][0])

    bench_runner = read("bench", "runner_near_bench")
    inside_runner = read("inside", "runner_near_bench")
    inside_door = read("inside", "threshold_edge")
    outside_door = read("outside", "threshold_edge")
    runner_error = float(np.linalg.norm(bench_runner - inside_runner, axis=1).max())
    door_error = float(np.abs(inside_door[:, 0] - outside_door[:, 0]).max())
    if max(runner_error, door_error) > 0.19:
        raise ValueError(
            f"Shared floor anchors disagree: runner={runner_error}, door={door_error}"
        )

    mat = read("outside", "mat_corners").mean(axis=0)
    opening = (inside_door + outside_door) / 2
    rear_wall = float(read("bench", "rear_floor_joint")[:, 1].mean())
    feet = read("bench", "bench_feet")
    ends = {
        name: np.array([foot[0], rear_wall - observations["target_wall_offset_tiles"]])
        for name, foot in zip(("cushion", "plant"), feet, strict=True)
    }
    uncertainty = observations["uncertainty_tiles"].copy()
    uncertainty["wall_y"] += (
        float(np.abs(inside_door[:, 1] - outside_door[:, 1]).max()) / 2
    )
    cases = {
        name: sightline(ends[end], mat, opening, uncertainty)
        | {"mirror_identification": end}
        for name, end in observations["mirror_observation"].items()
    }
    return {
        "grid_fit_residual_tiles": residuals,
        "runner_agreement_tiles": runner_error,
        "doorway_agreement_tiles": door_error,
        "mat_center_tiles": mat.tolist(),
        "doorway_ground_points_tiles": opening.tolist(),
        "uncertainty_tiles": uncertainty,
        "target_estimates_tiles": {end: foot.tolist() for end, foot in ends.items()},
        "full_input": cases,
    }


def panel(output: Path, case: str) -> None:
    canvas = Image.new("RGB", (1120, 6 + 400 * ((len(VIEWS) + 1) // 2)), "#eeece6")
    draw = ImageDraw.Draw(canvas)
    font = ImageFont.truetype("DejaVuSans.ttf", 18)
    labels = (
        "Mirror",
        "Shoe bench",
        "Inside the open door",
        "Outside landing",
        "Alongside the bench",
    )
    for index, (view, label) in enumerate(zip(VIEWS, labels, strict=True)):
        x, y = 8 + (index % 2) * 555, 9 + index // 2 * 400
        draw.text((x, y), f"{index + 1}  {label}", fill="#252e32", font=font)
        with Image.open(output / case / f"{view.name}.png") as image:
            canvas.paste(
                image.convert("RGB").resize((548, 370), Image.Resampling.LANCZOS),
                (x, y + 26),
            )
    canvas.save(output / f"{case}-originals.jpg", quality=94)


def rgb(path: Path) -> np.ndarray:
    with Image.open(path) as image:
        return np.asarray(image.convert("RGB"))


def review_observations(
    output: Path, observations: dict[str, Any], images: list[dict[str, Any]]
) -> dict[str, Any]:
    if observations.get("selected_views"):
        observed_images = [image["path"] for image in images]
    else:
        observed_images = [f"base/{view.name}.png" for view in VIEWS]
        observed_images.append(f"twin/{VIEWS[0].name}.png")
    if observations["rgb_sha256"] != {
        name: sha(rgb(output / name).tobytes()) for name in observed_images
    }:
        raise ValueError("An annotated original changed since the RGB measurements.")
    if "route" in observations:
        return measure(output, observations["route"])
    return source_witness(observations)


def review_pool(review: PoolReview) -> PoolAudit:
    output = review.root
    observations = read_json(review.observations) if review.observations else {}
    base, twin = (review.originals[variant] for variant in ("base", "twin"))
    selected = observations.get("selected_views") or None
    if selected:
        base, twin = (
            [image for image in images if image["view"] in selected[variant]]
            for variant, images in (("base", base), ("twin", twin))
        )
    world = json.loads((output / "private/world.json").read_text())["mat_visibility"]
    labelled = {case: "A" if visible else "B" for case, visible in world.items()}
    if set(labelled.values()) != {"A", "B"}:
        raise ValueError(
            f"The paired render does not flip the world answer: {labelled}."
        )

    source = (
        review_observations(output, observations, base + twin) if observations else {}
    )
    if "full_input" in source:
        perceived = {
            case: item["answer"] for case, item in source["full_input"].items()
        }
        if labelled != perceived:
            raise ValueError(f"Source and world disagree: {perceived}, {labelled}.")

    retained = {}
    for view in VIEWS[1:]:
        name = f"{view.name}.png"
        images = [
            rgb(output / case / name).astype(np.int16) for case in ("base", "twin")
        ]
        delta = np.abs(images[0] - images[1])
        retained[name] = {
            "max_channel_difference": int(delta.max()),
            "changed_pixels": int(np.any(delta, axis=2).sum()),
            "pixels_differing_by_more_than_8": int(np.any(delta > 8, axis=2).sum()),
        }
    if any(
        item["max_channel_difference"] > 16
        or item["pixels_differing_by_more_than_8"] > 32
        for item in retained.values()
    ):
        raise ValueError(f"A retained view exposes the intervention: {retained}")

    write_json(
        output / "audit.json",
        source
        | {
            "direct_world_answers": labelled,
            "retained_view_comparison": retained,
            "mirror_removed_possible_answers": sorted(set(labelled.values())),
        },
    )
    for name in ("base", "twin"):
        panel(output, name)

    if (
        review.observations
        and review.observations.resolve() != output / "observations.json"
    ):
        copyfile(review.observations, output / "observations.json")
    return PoolAudit(fields={"mirror_removed": base[1:]}, selected_views=selected)


def main() -> None:
    from spatial_benchmark.dataset.authoring.pipeline import review_pool as run_review

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("observations", type=Path, nargs="?")
    args = parser.parse_args()

    output = args.output.resolve()
    receipt = output / "private/captures.json"
    stage = read_json(receipt)["stage"] if receipt.is_file() else "realistic"
    run_review(CASE, output, stage, args.observations)


if __name__ == "__main__":
    main()
