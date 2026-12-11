"""Geometry and matched-state predicate checks for the outdoor screw lift."""

from copy import deepcopy
from json import loads
from math import asin, atan, degrees, pi
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]
QUESTION = (
    "The wax strip's cut edge records the screw's groove spacing lengthwise. The handle rises evenly, by one "
    "strip spacing per separate groove opening at the screw end in a full turn. The side views show the brass roller "
    "at its starting height. Turn the handle half a turn in the arrow's direction. Which tabs would the roller "
    "touch along the way? Try each tab in its pictured seat with the others removed. "
    "Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Tab {letter}" for letter in "ABCD"}
ROLES = ("wax_strip", "screw_mouth", "turn_plan", "tab_pair_ab", "tab_pair_cd")


def scene(variant: str = "base") -> Record:
    node = deepcopy(LAYOUT)
    if variant == "base":
        return node
    control = LAYOUT["controls"][variant]
    if "pitch_m" in control:
        node["thread_pitch_m"] = control["pitch_m"]
    if "starts_deg" in control:
        node["end_starts_azimuths_deg"] = control["starts_deg"]
    if "turn_sign" in control:
        node["rising_turn_sign"] = control["turn_sign"]
    if "tab_height" in control:
        label, band = control["tab_height"]
        node["tabs"][label]["height"] = band
    return node


def angle_as_turned(node: Record, tab: Record) -> float:
    return -node["rising_turn_sign"] * tab["clockwise_center_deg"]


def height_per_degree(node: Record) -> float:
    return len(node["end_starts_azimuths_deg"]) * node["thread_pitch_m"] / 360


def options(node: Record, uncertain: bool) -> Record:
    g = (
        node["prototype_uncertainty"]
        if uncertain
        else {name: 0 for name in node["prototype_uncertainty"]}
    )
    radius = node["roller_radius_m"]
    rho = node["roller_swing_radius_m"]
    turns = len(node["end_starts_azimuths_deg"])
    rates = [
        turns * (node["thread_pitch_m"] + factor * g["thread_pitch_m"]) / 360
        for factor in (-1, 1)
    ]
    angular = degrees(
        asin((radius + g["roller_r_m"]) / (rho - g["roller_arm_radius_m"]))
    )
    out = {}
    for label, tab in node["tabs"].items():
        mid = angle_as_turned(node, tab)
        width = tab["halfspan_deg"]
        group = g["tab_center_deg"]
        h0, h1 = tab["height"]
        assert tab["radius"][0] < (rho - g["roller_arm_radius_m"])
        assert (rho + g["roller_arm_radius_m"]) < tab["radius"][1]
        footprint = [
            mid - width - group - g["tab_halfspan_deg"] - angular,
            mid + width + group + g["tab_halfspan_deg"] + angular,
        ]
        aliases = [
            [footprint[0] + shift, footprint[1] + shift] for shift in (-360, 360)
        ]
        assert all(hi < 0 or lo > node["stroke_deg"] for lo, hi in aliases)
        center_heights = [
            rate * angle for rate in rates for angle in (mid - group, mid + group)
        ]
        z_at_mid = [
            min(center_heights) - g["zero_height_m"],
            max(center_heights) + g["zero_height_m"],
        ]
        hit_band = [
            h0 + g["height_edge_m"] - radius + g["roller_r_m"],
            h1 - g["height_edge_m"] + radius - g["roller_r_m"],
        ]
        witness = (
            mid - group > 0
            and mid + group < node["stroke_deg"]
            and hit_band[0] < z_at_mid[0]
            and z_at_mid[1] < hit_band[1]
        )
        window = [max(0, footprint[0]), min(node["stroke_deg"], footprint[1])]
        vertical = [
            rates[0] * window[0] - g["zero_height_m"],
            rates[1] * window[1] + g["zero_height_m"],
        ]
        excluded = (
            window[1] < window[0]
            or vertical[1] < h0 - g["height_edge_m"] - radius - g["roller_r_m"]
            or h1 + g["height_edge_m"] + radius + g["roller_r_m"] < vertical[0]
        )
        if excluded == witness:
            raise ValueError(
                f"Insufficient geometric margin for tab {label} in {node['thread_pitch_m']} m world."
            )
        margin = (
            min(z_at_mid[0] - hit_band[0], hit_band[1] - z_at_mid[1])
            if witness
            else max(
                h0 - g["height_edge_m"] - radius - g["roller_r_m"] - vertical[1],
                vertical[0] - h1 - g["height_edge_m"] - radius - g["roller_r_m"],
            )
        )
        out[label] = {
            "touch": witness,
            "center_turn_angle_deg": mid,
            "total_angular_guard_deg": [round(v, 5) for v in footprint],
            "height_at_tab_mid_m": [round(v, 6) for v in z_at_mid],
            "height_over_whole_guard_m": [round(v, 6) for v in vertical]
            if window[1] >= window[0]
            else None,
            "minimum_vertical_guard_m": round(margin, 6)
            if window[1] >= window[0]
            else None,
            "angular_expansion_deg": round(angular, 6),
            "periodic_gap_deg": (
                round(
                    min(
                        max(-hi, lo - node["stroke_deg"])
                        for lo, hi in (footprint, *aliases)
                    ),
                    6,
                )
                if window[1] < window[0]
                else None
            ),
        }
    return out


def audit() -> Record:
    result = {}
    for name in ("base", *LAYOUT["controls"]):
        node = scene(name)
        flags = options(node, uncertain=True)
        answer = "".join(label for label, status in flags.items() if status["touch"])
        target = "AC" if name == "base" else LAYOUT["controls"][name]["expected"]
        assert answer == target, (name, answer)
        lead = node["thread_pitch_m"] * len(node["end_starts_azimuths_deg"])
        result[name] = {
            "answer": answer,
            "pitch_m": node["thread_pitch_m"],
            "starts": len(node["end_starts_azimuths_deg"]),
            "lead_m": lead,
            "original_rises_per_turn_m": lead,
            "mean_crest_lead_angle_deg": degrees(
                atan(lead / (2 * pi * node["shaft_outer_radius"]))
            ),
            "check_enclosures": flags,
        }
    result["wrong_pitch_as_lead"] = result["omit_2"]["answer"]
    result["reversed_raising_direction"] = result["omit_3"]["answer"]
    return result
