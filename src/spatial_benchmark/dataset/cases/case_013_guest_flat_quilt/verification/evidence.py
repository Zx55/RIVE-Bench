"""Certify the geometry implied by independent landmarks in the native RGB sources."""

from pathlib import Path

from PIL import Image, ImageChops

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_013_guest_flat_quilt.verification.projective import (
    rectified,
)
from spatial_benchmark.verification.evidence.source import packet_annotations

Band = tuple[int, int]
PointBands = tuple[Band, Band]


def choice_difference(a: int, b: int, radius: int) -> int:
    if abs(a - b) <= 4 * radius:
        raise ValueError("A discrete photograph cue has no disjoint alternatives.")
    return 1 if a > b else -1


def fold_side(mark: Record, role: int, radius: int) -> bool:
    expected = ("near", "far") if role == 2 else ("left", "right")
    if (mark["pull_quadrant"], mark["hinges_quadrant"]) != expected:
        raise ValueError("The ordered board orientation cannot be registered.")
    raised = choice_difference(mark["free_x"], mark["seam_x"], radius)
    stationary = choice_difference(mark["rest_x"], mark["seam_x"], radius)
    if raised == stationary:
        raise ValueError("The lifted and stationary edges are on the same side.")
    return stationary == 1


def landing(mark: Record, radius: int) -> str:
    x = mark["tray_x"]
    costs = [abs(x - mark[f"{side}_runner_x"]) for side in ("left", "right")]
    closest = choice_difference(costs[0], costs[1], radius)
    return "left" if closest < 0 else "right"


def aligned(mark: Record, bay: str, radius: int) -> bool:
    return choice_difference(mark[bay]["pull_y"], mark[bay]["hinges_y"], radius) == 1


def moved(band: Band, right: bool, tolerance: int) -> Band:
    a, b = band
    low, high = (
        (min(abs(a), abs(b)), max(abs(a), abs(b)))
        if a * b > 0
        else (0, max(abs(a), abs(b)))
    )
    edges = low - 600 - tolerance, high - 600 + tolerance
    return edges if right else (-edges[1], -edges[0])


def intersect(from_first: Band, from_second: Band) -> Band:
    result = max(from_first[0], from_second[0]), min(from_first[1], from_second[1])
    if result[0] > result[1]:
        raise ValueError("Independent corners disagree about the shared slat edge.")
    return result


def slat_edges(
    mark: Record, bay: str, option: str, radius: int
) -> tuple[Band, Band, Band, Band]:
    a, b, c, d = (
        rectified(mark[f"{bay}_chart"], p, radius, 573) for p in mark[bay][option]
    )
    return (
        intersect(a[0], d[0]),
        intersect(b[0], c[0]),
        intersect(a[1], b[1]),
        intersect(c[1], d[1]),
    )


def option_result(
    p: PointBands, edges: tuple[Band, Band, Band, Band]
) -> tuple[bool, int]:
    x, y = p
    a, b, c, d = edges
    inside = min(x[0] - a[1], b[0] - x[1], y[0] - c[1], d[0] - y[1])
    outside = max(a[0] - x[1], x[0] - b[1], c[0] - y[1], y[0] - d[1])
    if inside > 0:
        return True, inside
    if outside > 0:
        return False, outside
    raise ValueError(f"A slat membership remains ambiguous: {p=} {edges=}.")


def solve(
    roles: dict[int, Record], radius: int, parallax: int, settling: int
) -> Record:
    flat = rectified(roles[1]["quilt_chart"], roles[1]["patch"], radius, 1200, parallax)
    width, length = fold_side(roles[2], 2, radius), fold_side(roles[3], 3, radius)
    bay = landing(roles[4], radius)
    forward = aligned(roles[5], bay, radius)
    # Reversing the tray flips both centered coordinates.
    point = (
        moved(flat[0], width == forward, settling),
        moved(flat[1], length == forward, settling),
    )
    options = {}
    for photo, layer in ((6, "AB"), (7, "CD")):
        for letter in layer:
            edges = slat_edges(roles[photo], bay, letter, radius)
            under, margin = option_result(point, edges)
            options[letter] = {
                "edges": [list(edge) for edge in edges],
                "under": under,
                "margin_mm": margin,
            }
    answer = "".join(letter for letter, result in options.items() if result["under"])
    return {
        "flat_patch_mm": [list(band) for band in flat],
        "chest_patch_mm": [list(band) for band in point],
        "width_positive": width,
        "length_positive": length,
        "bay": bay,
        "forward": forward,
        "settling_mm": settling,
        "answer": answer,
        "options": options,
    }


def difference(first: Path, second: Path) -> tuple[int, int, int, int] | None:
    with Image.open(first) as a, Image.open(second) as b:
        return ImageChops.difference(a.convert("RGB"), b.convert("RGB")).getbbox()


def source(root: Path, layout: Record, world: Record) -> Record:
    annotations = packet_annotations(root)
    files = {}
    native = {(row["variant"], row["view"]): row for row in world["captures"]}
    source_roles: dict[bool, dict[int, Record]] = {False: {}, True: {}}
    for item in annotations["images"]:
        role, alternate = item["role"], item["alternate"]
        n = native["base", role + (7 if alternate else 0)]
        if item["path"] != n["path"] or item["sha256"] != n["sha256"]:
            raise ValueError("An annotation names a different physical exposure.")
        path = root / item["path"]
        if sha(path.read_bytes()) != item["sha256"]:
            raise ValueError("An annotated physical RGB has changed.")
        files[alternate, role] = path
        source_roles[alternate][role] = item["marks"]

    def infer(role_marks: dict[int, Record]) -> Record:
        if set(role_marks) != set(range(1, 8)):
            raise ValueError("The proposal requires all seven ordered evidence roles.")
        return solve(
            role_marks,
            annotations["manual_tolerance_px"],
            annotations["patch_parallax_allowance_px"],
            annotations["fold_settling_mm"],
        )

    base = source_roles[False]
    changed = source_roles[True]
    audits = {"base": infer(base)}
    for role, mark in changed.items():
        changed_box = difference(files[False, role], files[True, role])
        if changed_box is None:
            raise ValueError("A matched completion never changes its own role.")
        audits[f"omit-{role}"] = infer(base | {role: mark}) | {
            "changed_rgb_box": list(changed_box)
        }
    if set(audits) != set(layout["worlds"]):
        raise ValueError("The native camera suite lacks exact omission completions.")
    for key in audits:
        inferred, truth = audits[key], layout["worlds"][key]
        if inferred["answer"] != truth["answer"]:
            raise ValueError(
                f"The original {key} photographs and exact geometric label disagree."
            )
        if not all(
            lo <= p <= hi
            for (lo, hi), p in zip(
                inferred["chest_patch_mm"], truth["chest_mm"], strict=True
            )
        ):
            raise ValueError(
                f"The isolated material point in {key} missed the reconstructed bounds."
            )
    for role in base:
        alt = native["twin", role]
        twin_file = root / alt["path"]
        if sha(twin_file.read_bytes()) != alt["sha256"]:
            raise ValueError(
                "A twin source file differs from its native camera receipt."
            )
        other = files[role == 2, role]
        if difference(other, twin_file) is not None:
            raise ValueError(
                "The independently rendered twin does not preserve retained RGBs."
            )
    return {
        "source_annotation_sha256": sha((root / "observations.json").read_bytes()),
        "readouts": audits,
        "necessity_checks": {
            str(role): {
                "changed": str(files[True, role].relative_to(root)),
                "retained_pngs": {
                    str(idx): sha(files[False, idx].read_bytes())
                    for idx in base
                    if idx != role
                },
                "different_label": audits[f"omit-{role}"]["answer"],
            }
            for role in changed
        },
        "tolerance_px_per_marker": annotations["manual_tolerance_px"],
        "patch_lift_parallax_px": annotations["patch_parallax_allowance_px"],
        "settling_per_axis_mm": annotations["fold_settling_mm"],
    }
