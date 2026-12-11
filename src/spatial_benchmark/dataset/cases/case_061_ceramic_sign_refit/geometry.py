"""Profiles, face registration and guarded glaze connectivity after refit."""

from copy import deepcopy
from itertools import permutations, pairwise
from json import loads
from math import hypot
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]
PARTS = "PQRS"
OPTIONS = {letter: f"Pair {letter}" for letter in "ABCD"}
ROLES = (
    "End seats",
    "First underside pair",
    "Second underside pair",
    "Glazed faces",
    "Lettered frame",
)
QUESTION = (
    "The four loose pieces fill the gap. Refit them glazed side up with the small top notches "
    "toward the red rail. Each buried lip must seat in its matching recess. "
    "Which lettered pairs would be joined by an unbroken painted stripe on the refitted face? "
    "Select all that apply. One or more may be correct."
)


def world(name: str) -> Record:
    data = deepcopy(LAYOUT)
    if name == "base":
        return data
    p = data["controls"][name]
    if "fixtures" in p:
        data["fixture"] = p["fixtures"]
    if "swap_back" in p:
        a, b = p["swap_back"]
        data["part_edges"][a], data["part_edges"][b] = (
            data["part_edges"][b],
            data["part_edges"][a],
        )
    if "stripe" in p:
        a, b, c, d = p["stripe"]
        data["face_stripes"][a][b][c] = d
    if "exit" in p:
        a, b = p["exit"]
        data["ends"][a] = b
    return data


def refit(data: Record) -> list[str]:
    fits = []
    profiles = data["part_edges"]
    for order in permutations(PARTS):
        first, last = data["fixture"]
        if profiles[order[0]][0] != first or profiles[order[-1]][1] != last:
            continue
        if all(profiles[a][1] == profiles[b][0] for a, b in pairwise(order)):
            fits.append("".join(order))
    return fits


def boundary(row: str, bit: int, data: Record) -> int:
    return data["row_centers"][row] + bit * data["state_shift"]


def continuity(data: Record, order: str) -> Record:
    strips = data["face_stripes"]
    results = {}
    for code in OPTIONS:
        c = [strips[p][code] for p in order]
        seams = list(
            zip(
                [data["starts"][code], *(v[1] for v in c)],
                [*(v[0] for v in c), data["ends"][code]],
                strict=True,
            )
        )
        center_gaps = [abs(a - b) * data["state_shift"] for a, b in seams]
        hit = (
            2 * (data["stripe_halfwidth"] - data["halfwidth_band"])
            - 2 * data["endpoint_band"]
        )
        miss = [
            g
            - 2 * (data["stripe_halfwidth"] + data["halfwidth_band"])
            - 2 * data["endpoint_band"]
            for g in center_gaps
        ]
        positive = all(G == 0 for G in center_gaps)
        if hit <= 0 or (not positive and max(miss) <= 0):
            raise ValueError("A continuous-band result lacks proper seam clearance.")
        results[code] = {
            "continuous": positive,
            "seam_profile": seams,
            "gaps_mm": center_gaps,
            "native_design_guard_mm": hit if positive else max(miss),
        }
    return {
        "answer": "".join(k for k, v in results.items() if v["continuous"]),
        "options": results,
    }


def feasibility(data: Record) -> Record:
    known = set(tuple(x) for x in data["profiles"].values())
    if len(known) != 4 or any(len(x) != 2 for x in known):
        raise ValueError("The backing profiles leave an unmatched repeated code.")
    min_space = min(b - a for a, b in pairwise(data["slot_stations"]))
    mating = (data["slot_clear_width"] - data["tongue_width"]) / 2
    miss = min_space - (data["slot_clear_width"] + data["tongue_width"]) / 2
    depth = data["pocket_depth"] - data["tongue_depth"]
    if min(mating, depth) < 2 or miss < 10:
        raise ValueError("The backing depth or widths become ambiguous.")
    w, h = data["tile_width"], data["height"]
    for x, y in data["id_round_hole"].values():
        if not (18 < x < w - 15 and 238 < y < h - 10):
            raise ValueError(
                "A keyed through-hole does not fit within the slot-free top border."
            )
        if hypot(x - data["common_key"][0], y - data["common_key"][1]) <= 18:
            raise ValueError("The common and individual through holes overlap.")
    step = min(b - a for a, b in pairwise(data["row_centers"].values()))
    internal_waviness = 8
    if (
        step
        - data["state_shift"]
        - 2 * (data["stripe_halfwidth"] + data["halfwidth_band"])
        - 2 * data["endpoint_band"]
        - internal_waviness
        < 10
    ):
        raise ValueError("Nearby bands could switch between unrelated letter rows.")
    return {
        "centered_slot_clearance_mm": mating,
        "tongue_depth_clearance_mm": depth,
        "unmatched_slot_separation_mm": miss,
        "inter_row_clearance_mm": step
        - data["state_shift"]
        - 2 * (data["stripe_halfwidth"] + data["halfwidth_band"])
        - 2 * data["endpoint_band"]
        - internal_waviness,
    }


def audit() -> Record:
    scenarios = {}
    for name in ("base", *LAYOUT["controls"]):
        data = world(name)
        matches = refit(data)
        if len(matches) != 1:
            raise ValueError(f"{name} has {len(matches)} physical refits.")
        outcome = continuity(data, matches[0])
        goal = "BD" if name == "base" else LAYOUT["controls"][name]["expected"]
        if outcome["answer"] != goal:
            raise ValueError(f"{name} gives {outcome['answer']} rather than {goal}.")
        scenarios[name] = {
            "order": matches[0],
            **outcome,
            "interface": feasibility(data),
        }
    base = world("base")
    best = [
        "".join(p)
        for p in permutations(PARTS)
        if len(continuity(base, "".join(p))["answer"]) == 3
    ]
    scenarios["paint_only"] = {
        "alternate_order": "QRSP",
        "orders_with_three_connections": best,
        **continuity(base, "QRSP"),
        "maximum_connections": max(
            len(continuity(base, "".join(p))["answer"]) for p in permutations(PARTS)
        ),
    }
    if (
        best != ["QRSP"]
        or scenarios["paint_only"]["maximum_connections"] != 3
        or scenarios["paint_only"]["answer"] != "ABC"
    ):
        raise ValueError("The paint-only decoy is too weak.")
    return scenarios
