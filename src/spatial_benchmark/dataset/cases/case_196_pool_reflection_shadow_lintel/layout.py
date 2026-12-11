"""Horizontal reflected ray, detached cast shadow, and both finite aperture panels."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.case import View

CASE_ID = "pool_reflection_shadow_lintel"
CORE = (1, 2, 3, 4, 5)
ROLES = {
    1: "Orange pendant in the actual still-water reflection",
    2: "Actual pendant shadow and physical reference post shadow",
    3: "Full extent of the near-screen opening",
    4: "Both independently bounded far-screen openings",
    5: "Common plan registration and lower eye stations",
    6: "Separate service lamp",
}
OPTIONS = {c: f"Position {c}" for c in "ABCD"}


def geometry() -> Record:
    b = {
        "camera_height": 2400,
        "reflection": 3200,
        "sun_slope": 2,
        "eye_height": 1800,
        "eyes": [-3000, -1000, 1500, 4000],
        "panels": [[3970, 4030], [4970, 5030]],
        "windows": [
            [-870, 2400, 1860, 3240],
            [-2200, -100, 2650, 3360],
            [120, 3200, 1880, 2540],
        ],
    }
    return {
        "worlds": {"base": b | {"shadow": 15200}, "twin": b | {"shadow": 11200}},
        "core": list(CORE),
        "controls": {},
    }


def point(w):
    s, q, e, k = [w[n] for n in ("shadow", "reflection", "camera_height", "sun_slope")]
    h = Q(e * (s - q), q + k * e)
    return s - k * h, h


def margins(w, *, use_near=True, use_far=True):
    x, z = point(w)
    results = []
    for eye in w["eyes"]:
        marks = []
        for opening, faces in zip(
            w["windows"], (w["panels"][0], *([w["panels"][1]] * 2)), strict=True
        ):
            y0, y1, z0, z1 = opening
            coords = [
                ((1 - Q(u, x)) * eye, w["eye_height"] + Q(u, x) * (z - w["eye_height"]))
                for u in faces
            ]
            marks.append(min(min(y - y0, y1 - y, hh - z0, z1 - hh) for y, hh in coords))
        results.append(
            min(marks[0] if use_near else 10**6, max(marks[1:]) if use_far else 10**6)
        )
    return results


def answer(w):
    return "".join(c for c, s in zip("ABCD", margins(w), strict=True) if s > 0)


def view(i):
    return View(i, ROLES[i], (0, 0, 1), (1, 0, 1), 30, f"v{i}")
