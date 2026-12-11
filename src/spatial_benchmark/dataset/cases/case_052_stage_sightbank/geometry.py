"""Recover the construction viewpoint and judge strict projected intersections."""

from copy import deepcopy
from itertools import product
from json import dumps, loads
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
Record = dict[str, Any]
Vec3 = tuple[float, float, float]


def layout() -> Record:
    return loads((ROOT / "layout.json").read_text())


def rival(world: Record, dropped: str) -> Record:
    move = world["omissions"][dropped]
    adjusted = deepcopy(world)
    if "red_planes" in move:
        adjusted["stripes"]["red"]["planes"] = move["red_planes"]
    elif "shift_blue_x" in move:
        for p in adjusted["stripes"]["blue"]["planes"]:
            p[0] += move["shift_blue_x"]
    elif "height" in move:
        adjusted["height"] = move["height"]
    else:
        beam = adjusted["pairs"][move["lift_back"]]["back"]
        beam[3] += move["amount"]
        beam[4] += move["amount"]
    return adjusted


def elevation_trace(points: list[list[float]], z: float) -> float:
    (a, low), (b, high) = points
    return a + (z - low) * (b - a) / (high - low)


def station(world: Record) -> Vec3:
    z = world["height"]
    return (
        elevation_trace(world["stripes"]["blue"]["planes"], z),
        elevation_trace(world["stripes"]["red"]["planes"], z),
        z,
    )


def pair_geometry(front: list[float], back: list[float], eye: Vec3) -> Record:
    xlo, xhi, yf, zf = front
    a, b, yb, za, zb = back
    ex, ey, ez = eye
    assert yb > yf > ey and abs(zb - za) > 1e-2
    ratio = (yb - ey) / (yf - ey)
    height_back = ez + ratio * (zf - ez)

    t = (height_back - za) / (zb - za)
    hit_x_back = a + t * (b - a)
    hit_x_front = ex + (hit_x_back - ex) / ratio
    dz = min(height_back - min(za, zb), max(za, zb) - height_back)
    dx = min(hit_x_front - xlo, xhi - hit_x_front)
    return {
        "projected_crossing_height_in_back_plane": height_back,
        "crossing_x_back": hit_x_back,
        "crossing_x_front": hit_x_front,
        "back_straddle_margin_m": dz,
        "front_extent_margin_m": dx,
        "crosses": dz > 0 and dx > 0,
    }


def evaluate(world: Record, eye: Vec3 | None = None) -> Record:
    actual = station(world) if eye is None else eye
    rows = {
        letter: pair_geometry(row["front"], row["back"], actual)
        for letter, row in world["pairs"].items()
    }
    return {
        "eye": actual,
        "rows": rows,
        "answer": [name for name, s in rows.items() if s["crosses"]],
    }


def tolerance(world: Record) -> Record:
    eye = station(world)
    view_box = [(s - r, s + r) for s, r in zip(eye, (0.095, 0.095, 0.055), strict=True)]
    guards = {}
    for name, row in world["pairs"].items():
        intervals = [(z - 0.025, z + 0.025) for z in row["front"] + row["back"]]
        margins = [
            pair_geometry(list(values[:4]), list(values[4:9]), tuple(values[9:]))
            for values in product(*intervals, *view_box)
        ]
        guards[name] = {
            field: [min(r[field] for r in margins), max(r[field] for r in margins)]
            for field in ("back_straddle_margin_m", "front_extent_margin_m")
        }
    for name, row in guards.items():
        s = (row["back_straddle_margin_m"], row["front_extent_margin_m"])
        assert all(x[0] > 0 for x in s) if name in "BD" else any(x[1] < 0 for x in s)
    return guards


def receipt(world: Record) -> Record:
    nominal = evaluate(world)
    assert nominal["answer"] == ["B", "D"]
    box = world["accessible_viewing_rectangle"]
    options = {}
    for omit in world["omissions"]:
        answer = evaluate(rival(world, omit))
        x, y, z = answer["eye"]
        assert box[0] < x < box[1] and box[2] < y < box[3] and z > 0
        assert answer["answer"] and answer["answer"] != nominal["answer"]
        options[omit] = answer
    guesses = {
        "decorative_grid_datum_intersection": evaluate(
            world,
            (world["chart_datums"]["cross_x"], world["chart_datums"]["cross_y"], 1.6),
        ),
        "viewpoint_one_pace_sideways": evaluate(world, station(rival(world, "02"))),
        "eye_at_low_notch": evaluate(world, station(rival(world, "03"))),
    }
    assert all(row["answer"] != nominal["answer"] for row in guesses.values())
    return {
        "nominal": nominal,
        "independent_corners": tolerance(world),
        "omissions": options,
        "shortcuts": guesses,
    }


if __name__ == "__main__":
    (ROOT / "geometry-receipt.json").write_text(
        dumps(receipt(layout()), indent=2) + "\n"
    )
