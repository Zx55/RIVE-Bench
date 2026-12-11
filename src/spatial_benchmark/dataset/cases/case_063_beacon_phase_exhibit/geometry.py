"""Relative angular alignment over one signed crank stroke and exact controls."""

from copy import deepcopy
from fractions import Fraction
from json import loads
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
ROLES = ("01", "02", "03", "04")
OPTIONAL = "05"
World = dict[str, Any]
CONTROLS = {
    "01": "longer_forward_stop",
    "02": "different_initial_red_phase_A",
    "03": "different_initial_red_phase_C",
    "04": "direction_preserving_drive",
}


def configuration() -> World:
    return loads((ROOT / "layout.json").read_text())


def alternative(w: World, role: str) -> World:
    changed = deepcopy(w)
    if role == "01":
        changed["drive"]["sweep_deg"] = 144
    elif role == "02":
        changed["dials"]["A"]["red_deg"] = 126
    elif role == "03":
        changed["dials"]["C"]["red_deg"] = 70
    elif role == "04":
        changed["drive"]["red_direction"] = 1
    else:
        raise ValueError(f"Unknown omitted role {role}.")
    return changed


def evaluate(w: World, angle_error: int = 4, stroke_error: int = 3) -> World:
    red_rate = w["drive"]["red_direction"]
    sweep = w["drive"]["sweep_deg"]
    result = {}
    for letter, dial in w["dials"].items():
        delta = (dial["red_deg"] - dial["cream_deg"]) % 360
        signed_rate = dial["cream_rate"] - red_rate
        relative_rate = abs(signed_rate)
        directed_gap = (delta if signed_rate >= 0 else 360 - delta) % 360
        advance = relative_rate * sweep
        yes = 0 < directed_gap < advance
        proof = None
        margin = None
        if relative_rate == 0:
            proof = min(delta, 360 - delta) > 2 * angle_error
        elif yes:
            proof = (
                directed_gap - 2 * angle_error > 0
                and advance - directed_gap
                > 2 * angle_error + relative_rate * stroke_error
            )
            margin = min(directed_gap, advance - directed_gap)
        else:
            proof = (
                directed_gap - 2 * angle_error > advance + relative_rate * stroke_error
                and directed_gap + 2 * angle_error < 360
            )
            margin = min(directed_gap - advance, 360 - delta)
        time = Fraction(directed_gap, relative_rate) if relative_rate else None
        result[letter] = {
            "initial_red_ahead_deg": delta,
            "initial_unsigned_gap_deg": min(delta, 360 - delta),
            "signed_closing_rate_deg_per_crank_degree": signed_rate,
            "directed_gap_to_next_alignment_deg": directed_gap,
            "maximum_closure_during_stroke_deg": advance,
            "first_alignment_crank_angle_deg": str(time) if time is not None else None,
            "minimum_guard_deg": margin,
            "verified_under_input_guard": proof,
            "aligns": yes,
        }
    assert all(row["verified_under_input_guard"] for row in result.values()), result
    return {
        "answer": "".join(k for k, row in result.items() if row["aligns"]),
        "stroke": sweep,
        "direction": red_rate,
        "pointer_error_deg": angle_error,
        "stroke_error_deg": stroke_error,
        "options": result,
    }
