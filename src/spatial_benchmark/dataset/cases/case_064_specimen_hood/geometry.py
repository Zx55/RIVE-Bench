"""Focus groups, hood registration and full-width obstruction guards."""

from copy import deepcopy
from json import loads
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]

QUESTION = (
    "Each specimen is mounted at the upper or lower reference level in its well. "
    "Lower the same hood over each well with its red key in the adapter. "
    "Which specimens would the hood avoid touching when fully seated? "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {k: f"Specimen {k}" for k in "ABCD"}
ROLE_NAMES = (
    "First focus close-up",
    "Second focus close-up",
    "Hood end",
    "Adapter",
    "Spare on the bench",
)


def world(name: str) -> Record:
    w = deepcopy(LAYOUT)
    if name == "base":
        return w
    c = w["control"][name]
    for key, z in c.get("levels", {}).items():
        w["specimens"][key]["level"] = z
    for key in ("ceiling_break", "well_key"):
        if key in c:
            w[key] = c[key]
    return w


def clearance(
    w: Record,
    use_center: bool = False,
    sharp_is_high: bool = False,
    use_spare: bool = False,
) -> Record:
    x_split = w["spare"]["ceiling_break"] if use_spare else w["ceiling_break"]
    handedness = w["well_key"]
    unit = w["unit_mm"]
    results = {}
    for key, p in w["specimens"].items():
        x, y = p["center"]
        r = 0 if use_center else p["radius"]
        t = p["level"]
        match = (
            (x - r < x_split)
            if handedness == "brass"
            else (x + r > w["width"] - x_split)
        )
        if sharp_is_high and key in w["witness_groups"]["2"]["samples"]:
            t = "high" if t == "low" else "low"
        ceiling = w["low_ceiling"] if match else w["high_ceiling"]
        nominal = ceiling - w[t + "_z"]
        lateral = (
            x_split - x + r if handedness == "brass" else x + r - (w["width"] - x_split)
        )
        wall = min(x - r, w["width"] - x - r, y - r, w["height"] - y - r)
        if wall <= 12:
            raise ValueError("A specimen extends beyond the hood skirt.")
        if not use_center and abs(lateral) <= 5:
            raise ValueError("The step overlap could straddle image uncertainty.")
        if nominal == 0:
            raise ValueError("The vertical comparison is ambiguous.")
        unit_guard = 3
        lateral_guard = max(0, abs(lateral) - 5)
        vertical_guard = abs(nominal) - unit_guard
        results[key] = {
            "clear": nominal > 0,
            "center_mm": [x * unit, y * unit],
            "radius_mm": r * unit,
            "height_mm": w[t + "_z"] * unit,
            "roof_clearance_mm": nominal * unit,
            "signed_low_roof_reach_mm": lateral * unit,
            "full_footprint_guard_mm": min(wall - 5, lateral_guard, vertical_guard)
            * unit,
            "lateral_guard_mm": lateral_guard * unit,
            "vertical_guard_mm": vertical_guard * unit,
            "wall_clearance_mm": wall * unit,
        }
    return {
        "answer": "".join(k for k, p in results.items() if p["clear"]),
        "options": results,
    }


def audit() -> Record:
    outcomes = {}
    for name in ("base", *LAYOUT["control"]):
        data = world(name)
        if (
            not data["low_z"]
            < data["low_ceiling"]
            < data["high_z"]
            < data["high_ceiling"]
        ):
            raise ValueError(
                "The holder and roof do not provide all three guarded comparisons."
            )
        output = clearance(data)
        answer = "AB" if name == "base" else LAYOUT["control"][name]["answer"]
        if output["answer"] != answer:
            raise ValueError(
                f"Wrong control {name}: {output['answer']}, expected {answer}."
            )
        outcomes[name] = output
    data = world("base")
    correct, socket = data["hood_key"], data["adapter_socket"]
    for coordinate in ("x_span", "y_span"):
        a, b = correct[coordinate]
        u, v = socket[coordinate]
        if not u + 2 <= a < b <= v - 2:
            raise ValueError("The red key does not have positive seating clearance.")
    a, b = socket["x_span"]
    if correct["top"] >= socket["depth"] or data["spare"]["lug_diameter"] <= b - a:
        raise ValueError("The actual hood and round-key spare lack distinct fit.")
    outcomes["incorrect_center"] = clearance(data, use_center=True)
    outcomes["incorrect_focus"] = clearance(data, sharp_is_high=True)
    outcomes["incorrect_spare"] = clearance(data, use_spare=True)
    if [
        outcomes[k]["answer"]
        for k in ("incorrect_center", "incorrect_focus", "incorrect_spare")
    ] != ["ABC", "ABD", "ABC"]:
        raise ValueError(
            "The interpretation pitted against the real evidence no longer changes an answer."
        )
    return outcomes


if __name__ == "__main__":
    from json import dumps

    print(dumps(audit(), indent=2))
