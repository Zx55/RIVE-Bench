"""Convert RGB-derived bounds into conservative gallery proof premises."""

from fractions import Fraction
from itertools import product
from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record

VIEW_OPENINGS = {"A": ((2, 0), (3, 0)), "C": ((2, 1), (3, 0))}
SOLID_PIERS = {"B": 2, "D": 3}


def crossing_range(
    eye: list[list[int]], target: list[list[int]], depth: list[int]
) -> tuple[Fraction, Fraction]:
    values = []
    for a, s, b, t, d in product(*eye[:2], *target[:2], depth):
        values.append(Fraction(a * (t - d) + b * (d - s), t - s))
    return min(values), max(values)


def trim_gap(gap: list[list[int]]) -> list[int]:
    return [gap[0][1], gap[1][0]]


def depth_hull(bank: Record) -> list[int]:
    return [bank["faces"][0][0], bank["faces"][1][1]]


def assert_band(value: int, band: list[int], feature: str) -> None:
    if not band[0] <= value <= band[1]:
        raise ValueError(
            f"The marked RGB band does not include the rendered {feature}."
        )


def gallery_source_model(measured: Record, scope: Record) -> Record:
    # Both bays are matched visually before the offset sum is applied.
    target_row = "5"
    target = measured["bays"][target_row] + [scope["disc_height"]]
    bounds = measured["closure"]
    closure = bounds | {"alias": measured["bays"]["13"][0], "world_row": 5000}
    for link, value in (
        ("p0", 4000),
        ("west", -18000),
        ("north", 0),
        ("east", 18000),
        ("rear", 1000),
    ):
        assert_band(value, bounds[link], link + " offset")
    assert_band(5000, measured["total"], "registered disc row")
    assert_band(5000, target[0], "front disc row")
    assert_band(2800, target[2], "center height")
    assert_band(17982, target[1], "front disc face")
    if measured["total"][1] >= closure["alias"][0]:
        raise ValueError("The two gallery bay registrations remain feasible.")

    options = {}
    for letter, row in zip("ABCD", (1000, 6000, 11000, 16000), strict=True):
        eye = measured["markers"][letter] + [scope["disc_height"]]
        assert_band(row, eye[0], f"{letter} marker row")
        assert_band(0, eye[1], f"{letter} marker depth")
        option = {"eye": eye, "target": target, "verdict": letter in VIEW_OPENINGS}
        if option["verdict"]:
            near, far = [depth_hull(measured["banks"][str(view)]) for view in (2, 3)]
            midrooms = [
                [eye[1][0], near[0]],
                [near[1], far[0]],
                [far[1], target[1][1]],
            ]
            apertures = [
                [
                    depth_hull(measured["banks"][str(view)]),
                    trim_gap(measured["banks"][str(view)]["gaps"][opening]),
                    [0, scope["lowest_lintel"]],
                ]
                for view, opening in VIEW_OPENINGS[letter]
            ]
            room_windows = [
                [depth, inside_band(eye, target, depth), scope["gallery_clear_height"]]
                for depth in midrooms
            ]
            full_sections = [
                room_windows[0],
                apertures[0],
                room_windows[1],
                apertures[1],
                room_windows[2],
            ]
            option["sections"] = full_sections
            option["banks"] = apertures
            for section in full_sections:
                check_crossing(eye, target, section, letter)
        else:
            bank = measured["banks"][str(SOLID_PIERS[letter])]
            pier = [bank["gaps"][0][1][1], bank["gaps"][1][0][0]]
            front, back = bank["faces"]
            inner = [front[1], back[0]]
            if inner[0] < inner[1]:
                depth = inner
                option["pier_basis"] = "Common interior slab between both bounded faces"
            else:
                depth = depth_hull(bank)
                option["pier_basis"] = "All possible face depths in the visible pier"
            wall = [depth, pier, [0, scope["lowest_lintel"]]]
            option["wall"] = wall
            check_crossing(eye, target, wall, letter)
        options[letter] = option

    return {"ready": scope["survey_completed"], "closure": closure, "options": options}


def inside_band(
    eye: list[list[int]], target: list[list[int]], depth: list[int]
) -> list[int]:
    lo, hi = crossing_range(eye, target, depth)
    return [floor(lo) - 25, ceil(hi) + 25]


def check_crossing(
    eye: list[list[int]], target: list[list[int]], section: list[list[int]], label: str
) -> None:
    depth, lateral, height = section
    lo, hi = crossing_range(eye, target, depth)
    if not (
        lateral[0] < lo <= hi < lateral[1]
        and height[0] < eye[2][0] <= eye[2][1] < height[1]
    ):
        raise ValueError(f"Option {label} is not stable across the marked RGB bands.")
