"""Metric graph and realizable ribbon edges for the two return hoods."""

from copy import deepcopy
from heapq import heappop, heappush
from json import loads
from math import cos, hypot, inf, pi, sin
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
LAYOUT = loads((ROOT / "layout.json").read_text())
Record = dict[str, Any]
Point3 = tuple[float, float, float]
QUESTION = (
    "Each letter marks a brass clasp on the upper run of the closed band and a silver clasp "
    "on the lower run. Use the pictured tape to join a pair by following one continuous edge "
    "of the band in either direction. You may cut the tape shorter. The colored tracers "
    "stop at each hood's mouths. The plaques give the length along either edge between the "
    "two straight runs. Which clasp pairs can be "
    "joined? Select all that apply. One or more may be correct."
)
OPTIONS = {letter: f"Pair {letter}" for letter in "ABCD"}
ROLES = (
    "Left return",
    "Right return",
    "Upper clasp survey",
    "Lower clasp survey",
    "Tape gauge",
)
MID_Z = 180


def unit2(a: tuple[float, float]) -> tuple[float, float]:
    length = hypot(*a)
    return a[0] / length, a[1] / length


def scene(name: str) -> Record:
    data = deepcopy(LAYOUT)
    if name == "base":
        return data
    controls = data["controls"][name]
    if "swap" in controls:
        i, value = controls["swap"]
        data["swaps"][i] = value
    for side in ("upper", "lower"):
        if side in controls:
            name, value = controls[side]
            data[f"{side}_clasps"][name] = value
    if "tape_length" in controls:
        data["tape_length"] = controls["tape_length"]
    return data


def helix_length(length: float, half_width: float, twist: bool, steps: int) -> float:
    if not twist:
        return length
    return sum(
        hypot(length, half_width * pi * 6 * t * (1 - t)) / steps
        for t in ((i + 0.5) / steps for i in range(steps))
    )


def extended_mm(data: Record, side: int) -> float:
    radius = data["return_radius"]
    target = data["return_lengths"][side] - pi * radius
    twist = data["swaps"][side]
    half = data["band_width"] / 2
    low, high = 0.0, target
    for _ in range(52):
        extension = (low + high) / 2
        need = extension + helix_length(extension, half, twist, 512)
        if need > target:
            high = extension
        else:
            low = extension
    result = (low + high) / 2
    check = result + helix_length(result, half, twist, 8192) + pi * radius
    if abs(check - data["return_lengths"][side]) > 0.01 or result < 45:
        raise ValueError("The finite return cannot realize its visible rim length.")
    return result


def cuff_rows(data: Record, side: int) -> list[tuple[Point3, Point3]]:
    direction = -1 if side == 0 else 1
    x0 = data["straight_length"] if side else 0
    radius, width = data["return_radius"], data["band_width"]
    extension = extended_mm(data, side)
    x1 = x0 + direction * extension
    twist = data["swaps"][side]
    rows = []
    for i in range(64):
        t = i / 64
        phi = pi * t * t * (3 - 2 * t) if twist else 0
        x = x0 + direction * extension * t
        z = MID_Z + radius
        wing = (width * cos(phi) / 2, width * sin(phi) / 2)
        rows.append(((x, wing[0], z + wing[1]), (x, -wing[0], z - wing[1])))
    w = (-1 if twist else 1) * width / 2
    for i in range(91):
        theta = pi * i / 90
        x = x1 + direction * radius * sin(theta)
        z = MID_Z + radius * cos(theta)
        rows.append(((x, w, z), (x, -w, z)))
    for i in range(1, 36):
        x = x1 - direction * extension * i / 35
        z = MID_Z - radius
        rows.append(((x, w, z), (x, -w, z)))
    return rows


def shortest(data: Record, letter: str, bias: int) -> Record:
    graph = {}

    def add(a: str, b: str, length: float, allowance: float) -> None:
        graph.setdefault(a, []).append((b, length + bias * allowance))
        graph.setdefault(b, []).append((a, length + bias * allowance))

    span = data["straight_length"]
    b = data["bands"]
    for station in ("upper", "lower"):
        eig, at = data[f"{station}_clasps"][letter]
        for e in range(2):
            a, z = [f"{station}.{j}.{e}" for j in range(2)]
            if e == eig:
                add(a, station, at, b["clasp_mm"])
                add(station, z, span - at, b["clasp_mm"] + b["straight_mm"])
            else:
                add(a, z, span, b["straight_mm"])
    for hood, swap in enumerate(data["swaps"]):
        for e in range(2):
            x, y = f"upper.{hood}.{e}", f"lower.{hood}.{e ^ int(swap)}"
            add(x, y, data["return_lengths"][hood], b["bend_mm"])

    best = {"upper": 0.0}
    queue = [(0.0, "upper", [])]
    while queue:
        distance, node, visited = heappop(queue)
        if node == "lower":
            return {"distance_mm": distance, "trace": [*visited, node]}
        if distance != best[node]:
            continue
        for nxt, step in graph[node]:
            cost = distance + step
            if cost < best.get(nxt, inf):
                best[nxt] = cost
                heappush(queue, (cost, nxt, [*visited, node]))
    return {"distance_mm": None, "trace": []}


def outcomes(data: Record) -> Record:
    flags = {}
    tape = data["tape_length"]
    budget = data["bands"]["tape_mm"]
    for letter in OPTIONS:
        nominal = shortest(data, letter, 0)
        low = shortest(data, letter, -1)["distance_mm"]
        high = shortest(data, letter, 1)["distance_mm"]
        yes = high is not None and high < tape - budget
        no = low is None or low > tape + budget
        if yes == no:
            raise ValueError(f"The geometric tape test is unresolved for {letter}.")
        flags[letter] = {
            "fits": yes,
            "nominal": nominal,
            "distance_band_mm": [low, high],
            "guard_mm": (tape - budget - high if yes else low - tape - budget)
            if low is not None
            else None,
        }
    return {
        "answer": "".join(a for a, r in flags.items() if r["fits"]),
        "options": flags,
    }


def audit() -> Record:
    audited = {}
    for name in ("base", *LAYOUT["controls"]):
        data = scene(name)
        answer = outcomes(data)
        want = "AD" if name == "base" else LAYOUT["controls"][name]["expected"]
        if answer["answer"] != want:
            raise ValueError(f"{name} supports {answer['answer']} rather than {want}.")
        limbs = [extended_mm(data, side) for side in (0, 1)]
        if (
            min(data["upper_clasps"][a][1] for a in OPTIONS) <= 35
            or max(data["lower_clasps"][a][1] for a in OPTIONS)
            >= data["straight_length"] - 35
        ):
            raise ValueError("A clasp overlaps a return mouth.")
        audited[name] = {
            **answer,
            "return_arm_extensions_mm": limbs,
            "stock_mm": data["tape_length"],
            "swaps": data["swaps"],
        }
    return audited
