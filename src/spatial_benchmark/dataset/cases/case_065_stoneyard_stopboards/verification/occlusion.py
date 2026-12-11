"""Check the physical cover along every potentially visible extremal sight line."""

from itertools import combinations

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_065_stoneyard_stopboards.layout import (
    FRAMES,
    WIDTH,
    P3,
)

Bounds = tuple[P3, P3]


def projected_box(bounds: Bounds, role: int, height: float) -> list[np.ndarray]:
    """Clip the physical box to the orthographic frame, then intersect its rays with a plane."""
    frame = FRAMES[role]
    right, up, normal = map(np.array, frame.basis())
    center = np.array(frame.center)
    x = frame.width_m / 2
    y = x * frame.height / WIDTH
    low, high = map(np.array, bounds)
    mat = np.vstack([np.eye(3), -np.eye(3), right, -right, up, -up])
    rhs = np.hstack(
        [
            high,
            -low,
            x + right @ center,
            x - right @ center,
            y + up @ center,
            y - up @ center,
        ]
    )
    points = []
    for axes in combinations(range(10), 3):
        face = list(axes)
        if abs(np.linalg.det(mat[face])) < 1e-8:
            continue
        p = np.linalg.solve(mat[face], rhs[face])
        if np.max(mat @ p - rhs) < 1e-7:
            points.append(p + normal * ((height - p[2]) / normal[2]))
    return points


def cassette_bounds(a: float, b: float) -> list[Bounds]:
    """Conservative boxes for the actual continuous U, rim rails and unused cap."""
    spare = 17.5 if a == 7.5 else 7.5
    outlines = [
        ((a - 0.55, -4.66, 0.044), (b + 0.55, -3.56, 0.239)),
        ((a - 0.55, -4.66, 0.044), (a + 0.55, -2.08, 0.239)),
        ((b - 0.55, -4.66, 0.044), (b + 0.55, -2.08, 0.239)),
        ((spare - 0.683, -2.43, 0.039), (spare + 0.683, -2.035, 1.278)),
        ((spare - 0.53, -2.34, 1.276), (spare + 0.53, -2.108, 1.328)),
    ]
    rails = [
        (a - 0.67, -4.78, b + 0.67, -4.66),
        (a + 0.55, -3.59, b - 0.55, -3.47),
        (a - 0.67, -4.74, a - 0.55, -1.99),
        (b + 0.55, -4.74, b + 0.67, -1.99),
        (a + 0.55, -3.56, a + 0.67, -1.99),
        (b - 0.67, -3.56, b - 0.55, -1.99),
    ]
    return outlines + [((x, y, 0.03), (u, v, 1.24)) for x, y, u, v in rails]


def camera_guards() -> Record:
    result = {}
    for role in (2, 3):
        for pick, (lo, hi) in (("K", (7.5, 12.5)), ("R", (12.5, 17.5))):
            vertex = [
                p
                for b in cassette_bounds(lo, hi)
                for p in projected_box(b, role, 1.371)
            ]
            guard = min(
                float(min(x - 6.31, 18.69 - x, y + 4.89, -1.13 - y))
                for x, y, _ in vertex
            )
            result[f"roof_role_{role}_{pick}"] = round(guard, 6)
    west_margin = FRAMES[3].center[0] - FRAMES[3].width_m / 2 - 5.172
    f = FRAMES[2]
    r = np.array(f.basis()[0])
    east_margin = (
        float(r @ (np.array([11.87, 0.172, 0]) - np.array(f.center))) - f.width_m / 2
    )
    result |= {
        "cropped_west_crest_role_3": round(west_margin, 6),
        "cropped_east_crest_role_2": round(east_margin, 6),
        "lintel_coverage_role_5": round(
            min(0.199 - 0.172, 0.236 - 0.172, 0.73 - 0.63) - 0.008, 6
        ),
    }
    if min(result.values()) <= 0.01:
        raise ValueError("An altered spill surface could enter a retained camera ray.")
    return result
