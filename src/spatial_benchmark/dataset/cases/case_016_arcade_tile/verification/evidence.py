"""Read both independent mating cues and the registered ray from RGB marks."""

from dataclasses import dataclass
from math import asin, atan2, ceil, cos, degrees, dist, floor, hypot, sin
from pathlib import Path
from typing import Self

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_016_arcade_tile.layout import (
    FRAME_HALF_MM,
    LETTERS,
    SOURCES,
)
from spatial_benchmark.dataset.packets.originals import original_images

XY = tuple[float, float]
MARK_ERROR_PX = 3
COLOR_ERROR_PX = 4


def turn(p: XY, q: int) -> XY:
    x, y = p
    return ((x, y), (-y, x), (-x, -y), (y, -x))[q % 4]


def as_pair(v: np.ndarray) -> XY:
    return float(v[0]), float(v[1])


@dataclass(frozen=True)
class SquareChart:
    center: np.ndarray
    axes: np.ndarray
    unit_px: float
    axis_error: float

    @classmethod
    def from_outline(cls: type[Self], corners: list[list[float]], half: int) -> Self:
        if len(corners) != 4:
            raise ValueError("Each source needs four visible square outline corners.")
        p0, p1, p2, p3 = np.asarray(corners, dtype=float)
        x = (p1 - p0 + p2 - p3) / 2
        y = (p3 - p0 + p2 - p1) / 2
        a, b = np.linalg.norm(x), np.linalg.norm(y)
        if (
            min(a, b) < 200
            or not 0.96 <= a / b <= 1.04
            or abs(np.dot(x, y)) > 0.035 * a * b
        ):
            raise ValueError("The marked outline does not support the square chart.")
        first = x / a
        second = np.asarray((first[1], -first[0]))
        if np.dot(second, y) < 0:
            raise ValueError(
                "Trace corners in a right-handed order for a direct overhead view."
            )
        axes = np.stack((first, second))
        return cls(
            np.mean(corners, axis=0),
            axes,
            (a + b) / (4 * half),
            asin(2 * MARK_ERROR_PX / min(a, b)),
        )

    def locate(self: Self, p: list[float], q: int = 0) -> XY:
        return turn(
            as_pair(self.axes @ (np.asarray(p) - self.center) / self.unit_px), q
        )


def signs(p: XY, bound: float) -> tuple[int, int]:
    if min(map(abs, p)) <= bound:
        raise ValueError("The marked feature cannot be assigned to one corner.")
    return (1 if p[0] > 0 else -1, 1 if p[1] > 0 else -1)


def inlay_turn(chart: SquareChart, marks: Record) -> int:
    triangle = chart.locate(marks["triangle"])
    dots = tuple(chart.locate(marks[f"dot_{i}"]) for i in (1, 2))
    alternatives = [q for q in range(4) if signs(turn(triangle, q), 250) == (-1, 1)]
    if len(alternatives) != 1:
        raise ValueError("The single triangular frame mark must identify one rotation.")
    q = alternatives[0]
    if (
        any(signs(turn(p, q), 250) != (1, -1) for p in dots)
        or not 12 <= dist(*dots) <= 58
    ):
        raise ValueError(
            "The two opposite pale dots do not corroborate the frame registration."
        )
    return q


def opposite_axis(a: XY, b: XY) -> int:
    for coordinate in range(2):
        cross = 1 - coordinate
        if (
            min(abs(a[coordinate]), abs(b[coordinate])) >= 266
            and a[coordinate] * b[coordinate] < 0
            and max(abs(a[cross]), abs(b[cross])) < 45
        ):
            return coordinate
    raise ValueError("The two extensions must show opposite ends of one square axis.")


def color_neighborhood(image: Image.Image, mark: list[float]) -> tuple[int, int, int]:
    x, y = (round(v) for v in mark)
    if not 3 <= x < image.width - 3 or not 3 <= y < image.height - 3:
        raise ValueError(f"An observed point falls outside the photo: {(x, y)}.")
    rgb = np.asarray(image.crop((x - 2, y - 2, x + 3, y + 3)))
    return tuple(int(v) for v in np.median(rgb, axis=(0, 1)))


def support_rgb(view: int, image: Image.Image, marks: Record) -> Record:
    rgb = {key: color_neighborhood(image, mark) for key, mark in marks.items()}
    if view == 1:
        ears = (rgb["ear_1"], rgb["ear_2"])
        bores = (rgb["bore_1"], rgb["bore_2"])
        if any(r - b < 15 for r, _, b in ears) or any(
            max(v) - min(v) > 27 for v in bores
        ):
            raise ValueError(
                "The native pixels must show both bronze ears and openings to gray packing foam."
            )
        tail, tip = (
            np.asarray(marks[key], dtype=float) for key in ("arrow_tail", "arrow_tip")
        )
        direction = tip - tail
        transverse = np.array((-direction[1], direction[0]))
        transverse *= 24 / np.linalg.norm(transverse)
        for fraction, head in ((0.24, False), (0.73, True)):
            axis = tail + fraction * direction
            for side in (-1, 1):
                r, g, _ = color_neighborhood(image, list(axis + side * transverse))
                if (g - r > 19) != head:
                    raise ValueError(
                        "The marked direction does not follow the actual painted arrowhead."
                    )
    else:
        tr, _, tb = rgb["triangle"]
        if tr - tb < 14 or any(min(rgb[f"dot_{i}"]) < 199 for i in (1, 2)):
            raise ValueError(
                "The single warm inlay and the pair of pale dots must both appear on the stone surround."
            )
    if view == 2:
        if rgb["post"][0] - rgb["post"][2] < 20 or any(
            sum(rgb[f"pocket_{i}"]) > sum(rgb["post"]) - 35 for i in (1, 2)
        ):
            raise ValueError("The post and the two dark pocket floors must be visible.")
    if view == 3:
        a, b, c, d = (rgb[p] for p in LETTERS)
        if not (
            a[1] - a[0] > 16
            and b[2] - b[0] > 18
            and c[0] - c[2] > 32
            and d[0] - d[1] > 36
        ):
            raise ValueError(
                "The four signed disk centers must carry the public colors."
            )
    return {p: list(v) for p, v in rgb.items()}


def linked_frames(root: Path, world: Record, obs: Record) -> dict[str, list[Record]]:
    captures = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    results = {}
    for variant, frames in original_images(root).items():
        if tuple(frame["view"] for frame in frames) != SOURCES:
            raise ValueError(
                "The profile, uncovered seat and covered court must be selected in order."
            )
        source = []
        for frame, row in zip(frames, obs["frames"][variant], strict=True):
            view = frame["view"]
            recorded = captures[variant, view]
            if (
                frame["sha256"] != row["sha256"]
                or recorded["sha256"] != frame["sha256"]
                or row["view"] != view
            ):
                raise ValueError(
                    "A cue annotation has a stale original or wrong order."
                )
            if not row["premise"].strip():
                raise ValueError(
                    "State how the visible features bind to the public geometry."
                )
            findings = recorded["findings"]
            if any(
                dist(mark, expected) > 8
                for mark, expected in zip(
                    row["corners"], findings["corners_px"], strict=True
                )
            ):
                raise ValueError(
                    "The observed square corners disagree with rendered mesh landmarks."
                )
            if set(row["marks"]) != set(findings["candidate_points_px"]) or any(
                dist(p, findings["candidate_points_px"][key]) > 8
                for key, p in row["marks"].items()
            ):
                raise ValueError(
                    "The observed marks do not match the rendered source roles."
                )
            with Image.open(root / frame["path"]) as image:
                if image.mode != "RGB" or list(image.size) != findings["image_size"]:
                    raise ValueError("Use the native RGB source frame.")
                colors = support_rgb(view, image, row["marks"])
                if view == 3:
                    validate_rims(image, row, findings)
            source.append(row | {"native_rgb": colors})
        results[variant] = source
    return results


def validate_rims(image: Image.Image, row: Record, rendered: Record) -> None:
    if set(row["rims"]) != set(LETTERS):
        raise ValueError("Mark both native rim edges for all four ceramic disks.")
    for letter, (left, right) in row["rims"].items():
        expected = rendered["rim_witness_px"][letter]
        if any(
            dist(actual, nominal) > 7
            for actual, nominal in zip((left, right), expected, strict=True)
        ):
            raise ValueError(
                "A photographed rim edge lies outside its evaluated centerline."
            )
        center = np.asarray(color_neighborhood(image, row["marks"][letter]))
        for (x, y), toward in ((left, 1), (right, -1)):
            inner = np.asarray(color_neighborhood(image, [x + 7 * toward, y]))
            outer = np.asarray(color_neighborhood(image, [x - 7 * toward, y]))
            if (
                np.max(np.abs(inner - center)) > 16
                or np.max(np.abs(outer - center)) < 23
            ):
                raise ValueError(
                    "The rim marks do not bracket the native ceramic color boundary."
                )


def rotate_pose(
    tile: SquareChart, tm: Record, recess: SquareChart, rm: Record
) -> Record:
    tail = np.asarray(tm["arrow_tail"])
    tip = np.asarray(tm["arrow_tip"])
    vec = as_pair(tile.axes @ (tip - tail))
    q_art = next(
        (
            q
            for q in range(4)
            if turn(vec, q)[0] > 0 and abs(turn(vec, q)[1]) < 0.12 * turn(vec, q)[0]
        ),
        None,
    )
    if q_art is None:
        raise ValueError("The native painted arrow has no stable signed plate axis.")
    q_recess = inlay_turn(recess, rm)
    tile_ears = opposite_axis(*(tile.locate(tm[f"ear_{i}"], q_art) for i in (1, 2)))
    pockets = opposite_axis(
        *(recess.locate(rm[f"pocket_{i}"], q_recess) for i in (1, 2))
    )
    holes = tuple(tile.locate(tm[f"bore_{i}"], q_art) for i in (1, 2))
    post = signs(recess.locate(rm["post"], q_recess), 82)
    allowed_ears = [q for q in range(4) if (tile_ears + q) % 2 == pockets]
    allowed_post = [
        q for q in range(4) if post in {signs(turn(p, q), 82) for p in holes}
    ]
    fit = [q for q in allowed_ears if q in allowed_post]
    if len(allowed_post) != 2 or len(fit) != 1:
        raise ValueError("The observed mating cues must intersect in one placement.")
    aligned_x, aligned_y = turn(vec, q_art)
    alpha = atan2(aligned_y, aligned_x)
    relative_error = (
        tile.axis_error + recess.axis_error + asin(2 * MARK_ERROR_PX / hypot(*vec))
    )
    return {
        "ears": allowed_ears,
        "bores": allowed_post,
        "turn": fit[0],
        "art_yaw": alpha,
        "relative_error": relative_error,
        "plate_axis": tile_ears,
        "pocket_axis": pockets,
        "hole_quadrants": [list(signs(p, 82)) for p in holes],
        "post_quadrant": list(post),
    }


def marker_bands(
    court: SquareChart, row: Record, pose: Record, center_play_mm: float
) -> Record:
    marks = row["marks"]
    q_court = inlay_turn(court, marks)
    alpha = pose["art_yaw"]
    combined_error = pose["relative_error"] + court.axis_error
    measured = {}
    signed = {}
    for letter in LETTERS:
        position = court.locate(marks[letter], q_court)
        heading_coords = turn(position, -pose["turn"])
        x, y = heading_coords
        u, v = x * cos(alpha) + y * sin(alpha), -x * sin(alpha) + y * cos(alpha)
        radius = dist(*row["rims"][letter]) / (2 * court.unit_px)
        min_edge_px = 2 * FRAME_HALF_MM * court.unit_px - 2 * MARK_ERROR_PX
        radial_error = (COLOR_ERROR_PX + 1) / court.unit_px + radius * (
            2 * MARK_ERROR_PX / min_edge_px
        )
        position_error = (
            (MARK_ERROR_PX + COLOR_ERROR_PX + 1) / court.unit_px
            + hypot(*position) * (2 * MARK_ERROR_PX / min_edge_px)
            + hypot(*position) * (2 * sin(combined_error / 2))
            + center_play_mm
        )
        ranges = {
            "forward": [floor(u - position_error), ceil(u + position_error)],
            "lateral": [floor(v - position_error), ceil(v + position_error)],
            "radius": [floor(radius - radial_error), ceil(radius + radial_error)],
        }
        forward, lateral, rim = (
            ranges[key] for key in ("forward", "lateral", "radius")
        )
        if rim[0] <= 0:
            raise ValueError(
                "The visible open disks require a positive conservative radius."
            )
        hit = min(forward[0], rim[0] + lateral[0], rim[0] - lateral[1])
        miss = max(-rim[1] - forward[1], lateral[0] - rim[1], -rim[1] - lateral[1])
        if max(hit, miss) <= 0:
            raise ValueError(
                f"Original metrology straddles the ray decision for {letter}."
            )
        signed[letter] = hit if hit > 0 else -miss
        measured[letter] = ranges
    winners = [p for p, margin in signed.items() if margin > 0]
    if len(winners) != 1:
        raise ValueError("The recovered arrow must hit exactly one original disk.")
    return {
        "bands": measured,
        "signed_margin_mm": signed,
        "answer": winners[0],
        "art_yaw_degrees": degrees(alpha),
        "angle_uncertainty_degrees": degrees(combined_error),
        "possible_seating_translation_mm": center_play_mm,
    }


def read_omissions(root: Path, world: Record) -> tuple[Record, str]:
    path = root / "private" / "omission-audit.json"
    audit = read_json(path)
    if audit["world_sha256"] != sha((root / "private" / "world.json").read_bytes()):
        raise ValueError("The omission review belongs to a different rendered world.")
    captures = {
        (row["variant"], row["view"]): row["sha256"]
        for row in world["captures_inspected"]
    }
    for i in SOURCES:
        control = audit["controls"][str(i)]
        expected = world["authored_layout"]["worlds"][f"omit-{i}"]["answer"]
        if control["answer"] != expected or expected == audit["base_answer"]:
            raise ValueError("The matched alternative must change the archived answer.")
        for j in SOURCES:
            pair = control["pairs"][str(j)]
            if (
                pair["base_sha256"] != captures["base", j]
                or pair["other_sha256"] != captures["base", 10 * i + j]
            ):
                raise ValueError(
                    "An omission comparison refers to stale rendered pixels."
                )
            if j != i and (
                pair["mean_abs_rgb"] > 0.03 or pair["pixels_above_six"] > 20
            ):
                raise ValueError(
                    "A retained frame deserves new optics or independent review."
                )
            if j == i and pair["max_channel_delta"] < 10:
                raise ValueError(
                    "The omitted source does not visibly reflect its intervention."
                )
    return audit, sha(path.read_bytes())


def source(root: Path, geometry: Record, world: Record) -> Record:
    obs = read_json(root / "observations.json")
    reviewed = linked_frames(root, world, obs)
    answers = {}
    half_clearance = geometry["recess_half_width"] - geometry["plate_half_width"]
    center_play = hypot(half_clearance, half_clearance)
    for variant, (tile, recess, court) in reviewed.items():
        plate_chart = SquareChart.from_outline(
            tile["corners"], geometry["plate_half_width"]
        )
        seat_chart = SquareChart.from_outline(recess["corners"], FRAME_HALF_MM)
        court_chart = SquareChart.from_outline(court["corners"], FRAME_HALF_MM)
        pose = rotate_pose(plate_chart, tile["marks"], seat_chart, recess["marks"])
        answers[variant] = pose | marker_bands(court_chart, court, pose, center_play)
    audit, digest = read_omissions(root, world)
    return {
        "readings": answers,
        "native_reviews": reviewed,
        "observations_sha256": sha((root / "observations.json").read_bytes()),
        "omission_audit": audit,
        "omission_audit_sha256": digest,
    }
