"""Private source experiments and conservative disjointness certificates."""

from itertools import combinations, product
from math import sqrt

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_042_hoop_display.geometry import summarize
from .rgb import SCALE

OPTIONS = "ABCD"
GUARD_UM = 7500


def strict_sign(bounds: list[list[int]], point: list[int]) -> tuple[bool, int]:
    a, b = bounds
    margin = min(point[0] - a[1], b[0] - point[1])
    if margin > 0:
        return True, margin
    margin = max(a[0] - point[1], point[0] - b[1])
    if margin > 0:
        return False, margin
    raise ValueError(
        f"An observed comparison may cross a wire edge: {bounds} versus {point}."
    )


def bounded_signs(p: Record, v: Record) -> tuple[list[bool], list[int]]:
    a, b = ("x", "y") if v["along_x"] else ("y", "x")
    out = [
        strict_sign(v["z"], p["z"]),
        strict_sign(p[b], v["offset"]),
        *(strict_sign(p[a], x) for x in v["extent"]),
    ]
    return [val for val, _ in out], [gap for _, gap in out]


def span_box(bands: list[list[int]]) -> list[int]:
    return [bands[0][0], bands[1][1]]


def strips(a: list[list[int]], b: list[list[int]]) -> list[tuple[list[int], list[int]]]:
    return [
        (span_box(a), b[0]),
        (span_box(a), b[1]),
        (a[0], span_box(b)),
        (a[1], span_box(b)),
    ]


def rod_boxes(reading: Record) -> dict[str, list[list[list[int]]]]:
    frames = {
        k: [[a, b, h["z"]] for a, b in strips(h["x"], h["y"])]
        for k, h in reading["brass"].items()
    }
    frames.update(
        {
            k: [
                [t, v["offset"], z] if v["along_x"] else [v["offset"], t, z]
                for t, z in strips(v["extent"], v["z"])
            ]
            for k, v in reading["rings"].items()
        }
    )
    return frames


def gap_sq(a: list[list[int]], b: list[list[int]]) -> int:
    return sum(max(p[0] - q[1], q[0] - p[1], 0) ** 2 for p, q in zip(a, b, strict=True))


def source_disjoint(reading: Record) -> Record:
    rods = rod_boxes(reading)
    pair = {
        f"{a}/{b}": min(gap_sq(p, q) for p, q in product(rods[a], rods[b]))
        for a, b in combinations(rods, 2)
    }
    if min(pair.values()) <= GUARD_UM**2:
        raise ValueError("Source outline bands do not separate every wire pair.")
    return {
        "min_ideal_rod_mm": sqrt(min(pair.values())) / 1000,
        "squared_gaps_um": pair,
        "allowance_um": GUARD_UM,
        "robustly_disjoint": True,
    }


def source_verdicts(reading: Record) -> Record:
    selected = reading["brass"][reading["ribbon"]["selected"]]
    results = {}
    for letter in OPTIONS:
        ring = reading["rings"][letter]
        signs, margin = bounded_signs(selected, ring)
        h, in_plane, first, second = signs
        crossing_count = int(h and in_plane) * (first + second)
        results[letter] = {
            "signs": signs,
            "margins_um": margin,
            "crossings": crossing_count,
            "linked": crossing_count == 1,
        }
    answer = "".join(letter for letter, row in results.items() if row["linked"])
    return {
        "option_checks": results,
        "answer": answer,
        "wire_guard": source_disjoint(reading),
    }


def world_record(world: Record) -> Record:
    def d(v: int | float) -> int:
        return round(v * SCALE)

    return {
        "upper": world["tagged"] == "upper",
        "brass": {
            name: {
                "x": list(map(d, frame["x"])),
                "y": list(map(d, frame["y"])),
                "z": d(frame["z"]),
            }
            for name, frame in world["brass"].items()
        },
        "rings": {
            v["tag"]: {
                "along_x": v["axis"] == "x",
                "offset": d(v["offset"]),
                "extent": list(map(d, v["span"])),
                "z": list(map(d, v["z"])),
            }
            for v in world["hoops"].values()
        },
        "answer": summarize(world)["answer"],
    }
