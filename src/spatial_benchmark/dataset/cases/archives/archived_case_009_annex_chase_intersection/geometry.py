"""Finite-cylinder classification with paired-socket disambiguation."""

from copy import deepcopy
from itertools import product
from json import loads
from pathlib import Path
from typing import Any

import numpy as np

ROOT = Path(__file__).resolve().parent
ROLES = ("01", "02", "03", "04", "05", "06")
World = dict[str, Any]
NAMES = {
    "01": "west_socket_alternate_matching_east",
    "02": "east_socket_alternate_matching_west",
    "03": "raised_route_A",
    "04": "inboard_route_C",
    "05": "route_D_shifted_across_the_room",
    "06": "different_installed_chase",
}


def configuration() -> World:
    return loads((ROOT / "layout.json").read_text())


def endpoints(w: World) -> tuple[np.ndarray, np.ndarray]:
    i, j = w["installed"]
    return np.array(w["west_sockets"][i]), np.array(w["east_sockets"][j])


def at_station(w: World, west: np.ndarray, east: np.ndarray) -> np.ndarray:
    part = (w["inspection_station"] - west[0]) / (east[0] - west[0])
    return west + part * (east - west)


def witness(w: World) -> np.ndarray:
    return at_station(w, *endpoints(w))


def alternative(w: World, role: str) -> World:
    other = deepcopy(w)
    seen = witness(w)
    t = w["inspection_station"] / 8
    if role == "01":
        end = np.array(w["east_sockets"][0])
        other["west_sockets"][0] = ((seen - t * end) / (1 - t)).tolist()
        other["installed"] = [0, 0]
    elif role == "02":
        start = np.array(w["west_sockets"][1])
        other["east_sockets"][0] = ((seen - (1 - t) * start) / t).tolist()
        other["east_sockets"][1][1] = 3.56
        other["installed"] = [1, 0]
    elif role == "03":
        for point in other["trial_lines"]["A"]:
            point[2] += 0.80
    elif role == "04":
        for point in other["trial_lines"]["C"]:
            point[0] -= 1.32
            point[2] -= 0.78
    elif role == "05":
        other["trial_lines"]["D"][0][1] = 0.77
        other["trial_lines"]["D"][1][1] = 0.88
    elif role == "06":
        other["installed"] = [1, 0]
    else:
        raise ValueError(f"Unknown omitted role {role}")
    return other


def dot_band(
    first: np.ndarray, second: np.ndarray, eps1: float, eps2: float
) -> tuple[float, float]:
    corners = np.array(
        [
            (first + u * eps1) * (second + v * eps2)
            for u, v in product((-1, 1), repeat=2)
        ]
    )
    return float(corners.min(axis=0).sum()), float(corners.max(axis=0).sum())


def closest(
    a: np.ndarray,
    b: np.ndarray,
    start: np.ndarray,
    end: np.ndarray,
    radius: float,
    eps: float,
) -> World:
    d = end - start
    from_start = a - start
    e = b - a
    length2 = float(d @ d)
    z0 = float(from_start @ d) / length2
    zrate = float(e @ d) / length2
    if abs(zrate) > 1e-12:
        values = sorted((-z0 / zrate, (1 - z0) / zrate))
        lo, hi = max(0.0, values[0]), min(1.0, values[1])
    else:
        lo, hi = (0.0, 1.0) if 0 < z0 < 1 else (1.0, 0.0)
    n0, nrate = from_start - z0 * d, e - zrate * d
    tm = float(-(n0 @ nrate) / (nrate @ nrate))
    info = {
        "infinite_pair_along_route": tm,
        "infinite_pair_along_axis": z0 + tm * zrate,
        "infinite_pair_distance_m": float(np.linalg.norm(n0 + tm * nrate)),
        "finite_cap_clip_interval": [lo, hi],
    }
    if hi <= lo:
        if min((a - end) @ d, (b - end) @ d) > 0:
            boundary = end
            normal = d
        else:
            boundary = start
            normal = -d
        norm = np.linalg.norm(normal)
        bands = [dot_band(p - boundary, normal, 2 * eps, 2 * eps) for p in (a, b)]
        minimum = min(k[0] for k in bands) / norm
        if minimum > 0:
            return info | {
                "enters": False,
                "explanation": "beyond_terminal_cap",
                "guard_type": "axial_projection_above_zero",
                "guard_m": float(minimum),
            }
        pairs = []
        for p in (a, b):
            axis_pos = float(np.clip((p - start) @ d / (d @ d), 0, 1))
            pairs.append(p - (start + axis_pos * d))
        for p in (start, end):
            route_pos = float(np.clip((p - a) @ e / (e @ e), 0, 1))
            pairs.append(a + route_pos * e - p)
        normal = min(pairs, key=np.linalg.norm)
        normal /= np.linalg.norm(normal)
        gap = min(a @ normal, b @ normal) - max(start @ normal, end @ normal)
        guard = gap - 2 * eps * np.abs(normal).sum() - (radius + eps)
        return info | {
            "enters": False,
            "guard_type": "positive_plane_gap",
            "separating_normal": normal.tolist(),
            "guard_m": float(guard),
        }
    t = float(np.clip(tm, lo, hi))
    s = z0 + zrate * t
    route = a + t * e
    axis = start + s * d
    dist = float(np.linalg.norm(route - axis))
    info |= {
        "closest_feasible_route_fraction": t,
        "same_axis_fraction": s,
        "closest_feasible_radial_m": dist,
    }
    if dist < radius:
        radial = float(np.linalg.norm(np.abs(route - axis) + 2 * eps))
        lower_cap = dot_band(route - start, d, 2 * eps, 2 * eps)[0] / np.linalg.norm(d)
        upper_cap = dot_band(end - route, d, 2 * eps, 2 * eps)[0] / np.linalg.norm(d)
        return info | {
            "enters": True,
            "witness_route": route.tolist(),
            "witness_axis": axis.tolist(),
            "guard_type": "positive_axial_caps_and_radial_bound",
            "guard_m": min(radius - eps - radial, lower_cap, upper_cap),
        }
    norm = route - axis
    norm /= np.linalg.norm(norm)
    separation = min(a @ norm, b @ norm) - max(start @ norm, end @ norm)
    guard = separation - 2 * eps * np.abs(norm).sum() - (radius + eps)
    return info | {
        "enters": False,
        "separating_normal": norm.tolist(),
        "guard_type": "positive_plane_gap",
        "guard_m": float(guard),
    }


def evaluate(w: World, eps: float = 0.026) -> World:
    start, end = endpoints(w)
    rows = {}
    for k, (p, q) in w["trial_lines"].items():
        rows[k] = closest(np.array(p), np.array(q), start, end, w["inner_radius"], eps)
    mid = witness(w)
    rival = {}
    for i, a in enumerate(w["west_sockets"]):
        for j, b in enumerate(w["east_sockets"]):
            key = f"{i}{j}"
            u = at_station(w, np.array(a), np.array(b))
            rival[key] = {
                "cross_section_center": u.tolist(),
                "midpoint_residual_m": float(np.linalg.norm(u - mid)),
            }
    return {
        "answer": "".join(k for k, v in rows.items() if v["enters"]),
        "active_centers": [start.tolist(), end.tolist()],
        "inspection_center": mid.tolist(),
        "optical_socket_associations": rival,
        "coordinate_and_radius_guard_m": eps,
        "option_results": rows,
    }
