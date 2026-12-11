"""Bounded tray, recorded cord turns and independent answer-changing worlds."""

from copy import deepcopy
from itertools import pairwise
from json import loads
from math import cos, hypot, pi, radians, sin
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]
Point = tuple[float, float]
ROLES = (
    "A and C · Post bays",
    "B and D · Post bays",
    "A and C · Return bays",
    "B and D · Return bays",
)
OPTIONS = {i: f"Cord {i}" for i in "ABCD"}
QUESTION = (
    "With the survey covers removed, keep each cord threaded through both guides in the positions shown. "
    "You may feed or take up slack at the reel and pass parts of the cord over one another, "
    "keeping the cord inside its tray and below both post caps. "
    "Which cords can be made straight between their guides? "
    "Select all that apply. One or more may be correct."
)


def world(name: str) -> Record:
    scene = deepcopy(LAYOUT)
    scene["bypasses"] = {}
    if name == "base":
        return scene
    control = scene["controls"][name]
    if "bypass" in control:
        letter, branch = control["bypass"]
        scene["bypasses"][letter] = branch
    if "order" in control:
        letter, order = control["order"]
        scene["routes"][letter] = order
    return scene


def mouth_points(node: Record) -> dict[int, Point]:
    d = node["arc_gap_half_angle_deg"]
    y = node["mouth_y_mm"]
    points = {}
    for name, (a, b) in node["ports"].items():
        wx = node["post_centers_mm"]["left" if name[0] == "L" else "right"][0]
        xoff = (
            sin(radians(d))
            * node["loop_radii_mm"]["inner" if name[1] == "I" else "outer"]
        )
        points.update({a: (wx - xoff, y), b: (wx + xoff, y)})
    return points


def bow(node: Record, branch: str, bypass: bool) -> list[Point]:
    a, b = node["ports"][branch]
    mouth = mouth_points(node)
    p, q = mouth[a], mouth[b]
    if bypass:
        short = [
            (p[0] + (q[0] - p[0]) * i / 60, p[1] + 12 + 17 * sin(pi * i / 60))
            for i in range(61)
        ]
        return [p, *short, q]
    wx, wy = node["post_centers_mm"]["left" if branch[0] == "L" else "right"]
    radius = node["loop_radii_mm"]["inner" if branch[1] == "I" else "outer"]
    gap = radians(node["arc_gap_half_angle_deg"])
    start = -pi / 2 - gap
    stop = -pi / 2 + gap - 2 * pi
    arc = [
        (
            wx + radius * cos(start + (stop - start) * i / 160),
            wy + radius * sin(start + (stop - start) * i / 160),
        )
        for i in range(161)
    ]
    return [p, *arc, q]


def order(node: Record, letter: str) -> list[tuple[int, int]]:
    links = []
    previous = 0
    for leg in node["routes"][letter]:
        a, b = node["ports"][leg[:2]]
        if leg[-1] == "-":
            a, b = b, a
        links.append((previous, a))
        previous = b
    links.append((previous, 9))
    return links


def return_sections(node: Record, letter: str) -> dict[tuple[int, int], list[Point]]:
    marks = mouth_points(node)
    marks[0], marks[9] = (tuple(g[:2]) for g in node["guide_endpoints_mm"])
    result = {}
    links = sorted(order(node, letter), key=lambda pair: (min(pair), max(pair)))
    for j, (a, b) in enumerate(links):
        vx, vy = marks[a]
        wx, wy = marks[b]
        floor = -81 - 25 * j
        bend = 6
        sx = 1 if wx > vx else -1
        sy = 1 if floor > vy else -1
        ty = 1 if wy > floor else -1
        result[a, b] = [
            (vx, vy),
            (vx, floor - bend * sy),
            (vx + bend * sx, floor),
            (wx - bend * sx, floor),
            (wx, floor + bend * ty),
            (wx, wy),
        ]
    return result


def active_parts(node: Record, letter: str) -> list[Record]:
    returns = order(node, letter)
    curves = return_sections(node, letter)
    result = []
    for i, name in enumerate(node["routes"][letter]):
        a, b = returns[i]
        result.append({"conn": [a, b], "path": curves[a, b]})
        q = bow(node, name[:2], node["bypasses"].get(letter) == name[:2])
        if name[-1] == "-":
            q.reverse()
        result.append({"arch": name[:2], "path": q})
    a, b = returns[-1]
    result.append({"conn": [a, b], "path": curves[a, b]})
    return result


def inverse(s: str) -> str:
    return s.swapcase()


def reduce_turns(turns: str) -> tuple[str, list[str]]:
    state = []
    history = []
    for token in turns:
        if state and state[-1] == inverse(token):
            state.pop()
        else:
            state.append(token)
        history.append("".join(state))
    return "".join(state), history


def result(node: Record, letter: str) -> Record:
    sequence = ""
    for b in node["routes"][letter]:
        if node["bypasses"].get(letter) == b[:2]:
            continue
        entry = "l" if b[0] == "L" else "r"
        sequence += entry if b[-1] == "+" else inverse(entry)
    reduced, history = reduce_turns(sequence)
    total = {
        "left": sequence.count("l") - sequence.count("L"),
        "right": sequence.count("r") - sequence.count("R"),
    }
    return {
        "turns": sequence,
        "free_reduction_steps": history,
        "reduced": reduced,
        "net_rotations": total,
        "straightens": not reduced,
        "return_connections": order(node, letter),
    }


def feasibility(node: Record) -> Record:
    xmin, ymin, xmax, ymax = node["board_mm"]
    small, big = [node["loop_radii_mm"][k] for k in ("inner", "outer")]
    a, b = node["post_centers_mm"].values()
    tube = node["cord_radius_mm"]
    cap = node["cap_radius_mm"]
    floor = node["mouth_y_mm"]
    if (
        min(
            small - cap - tube,
            big - small - 2 * tube,
            hypot(a[0] - b[0], a[1] - b[1]) - 2 * (big + tube),
        )
        < 22
    ):
        raise ValueError(
            "A photographed loop is too close to a post or a neighboring loop."
        )
    ext = []
    for name in node["ports"]:
        for bypass in (False, True):
            line = bow(node, name, bypass)
            ext.extend(
                min(x - xmin, xmax - x, y - ymin, ymax - y) - tube for x, y in line
            )
            if bypass and max(y for _, y in line) >= min(a[1], b[1]) - cap - tube:
                raise ValueError(
                    "The nominal bypass unnecessarily touches a post's ray."
                )
    if min(ext) < 20:
        raise ValueError("A printed configuration lies near the tray boundary.")
    c0, c1 = node["guide_endpoints_mm"]
    picked = list(mouth_points(node).values())
    smallest_port_sep = min(v[0] - u[0] for u, v in pairwise(sorted(picked)))
    if (
        smallest_port_sep < 13
        or c0[1] != c1[1]
        or c1[2] + tube >= node["cap_bottom_mm"]
        or floor <= c0[1]
    ):
        raise ValueError(
            "The guides or return geometry leave inadequate physical space."
        )
    for route in node["routes"].values():
        if {a[:2] for a in route} != set(node["ports"]):
            raise ValueError(
                "A branch is not traversed exactly once in a valid arrangement."
            )
    return {
        "inner_loop_to_cap_guard_mm": small - cap - tube,
        "loop_to_loop_radial_guard_mm": big - small - 2 * tube,
        "separation_between_post_families_mm": hypot(a[0] - b[0], a[1] - b[1])
        - 2 * (big + tube),
        "minimum_board_edge_guard_mm": min(ext),
        "minimum_port_spacing_mm": smallest_port_sep,
        "straight_path_post_guard_mm": min(a[1], b[1]) - c0[1] - cap - tube,
        "clip_height_range_mm": [c0[2], c1[2]],
    }


def audit() -> Record:
    verdicts = {}
    for name in ("base", *LAYOUT["controls"]):
        data = world(name)
        d = {mark: result(data, mark) for mark in OPTIONS}
        answer = "".join(k for k, r in d.items() if r["straightens"])
        expected = "BC" if name == "base" else LAYOUT["controls"][name]["answer"]
        if answer != expected:
            raise ValueError(f"{name} yields {answer}, expected {expected}.")
        verdicts[name] = {"answer": answer, "options": d, "physical": feasibility(data)}
    net = [
        sum(abs(v) for v in p["net_rotations"].values())
        for p in verdicts["base"]["options"].values()
    ]
    if any(net):
        raise ValueError(
            "The per-post winding shortcut no longer offers the intended wrong answer."
        )
    return verdicts


if __name__ == "__main__":
    from json import dumps

    print(dumps(audit(), indent=2))
