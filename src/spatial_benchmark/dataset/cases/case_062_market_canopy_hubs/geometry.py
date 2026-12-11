"""Exact sector layouts and a common-hub geometric witness for each stock fan."""

from dataclasses import dataclass, replace
from functools import cache
from itertools import pairwise
from math import acos, atan2, cos, degrees, radians, sin, sqrt, tau

import numpy as np

ORDER = "ABCD"
KEYS = ("round", "slot", "square", "fork")
FRONT = ((3, 4, 5, 4), (4, 3, 5, 4), (4, 3, 5, 4), (4, 5, 5, 4))
REAR = ((3, 4, 5, 4), (3, 4, 4, 3), (4, 3, 5, 4), (4, 5, 4, 3))
PAIRED = ("fork", "round", "square", "slot")
REAR_ORDER = ("square", "fork", "slot", "round")
DETENTS = 32
SEAM_ELEVATION = 45
RADIUS_MM = 322
SURVEY_TILT = 13


@dataclass(frozen=True)
class World:
    front: tuple[tuple[int, ...], ...]
    rear: tuple[tuple[int, ...], ...]
    paired: tuple[str, ...]
    wide_pitch: int = 5
    template: tuple[int, int] = (7, 25)

    def total(self, symbols: tuple[int, ...]) -> int:
        return sum(self.wide_pitch if s == 5 else s for s in symbols)

    def totals(self) -> dict[str, int]:
        return {
            option: self.total(self.front[i])
            + self.total(self.rear[KEYS.index(self.paired[i])])
            for i, option in enumerate(ORDER)
        }

    def seams(self, index: int) -> tuple[int, int]:
        front = self.front[index]
        rear = self.rear[KEYS.index(self.paired[index])]
        # The stock surveys both face their gold edge. The mounted circuit
        # returns through the rear half in reversed survey order.
        return self.total(front[:2]), self.total(front + rear[2:])

    def answer(self) -> str:
        return "".join(
            option
            for index, (option, total) in enumerate(self.totals().items())
            if total == DETENTS and self.seams(index) == self.template
        )


BASE = World(FRONT, REAR, PAIRED)
WORLDS = {
    "base": BASE,
    "1": replace(BASE, front=(*FRONT[:2], (4, 5, 4, 3), FRONT[3])),
    "2": replace(BASE, rear=(*REAR[:3], (4, 3, 5, 4))),
    "3": replace(BASE, paired=(PAIRED[1], PAIRED[0], *PAIRED[2:])),
    "4": replace(BASE, paired=(*PAIRED[:2], PAIRED[3], PAIRED[2])),
    "5": replace(BASE, template=(7, 23)),
}


def ray(azimuth: float, elevation: float) -> np.ndarray:
    a, e = radians(azimuth), radians(elevation)
    return np.array([cos(a) * cos(e), sin(a) * cos(e), sin(e)])


def at_distances(
    a: np.ndarray, b: np.ndarray, first: int, second: int
) -> tuple[np.ndarray, ...]:
    """Intersect the two affine dot-product planes with the unit sphere."""
    p, q = cos(first * tau / 32), cos(second * tau / 32)
    inner = float(a @ b)
    midpoint = ((p - inner * q) * a + (q - inner * p) * b) / (1 - inner**2)
    offset_sq = 1 - float(midpoint @ midpoint)
    if offset_sq <= 1e-9:
        return ()
    normal = np.cross(a, b)
    normal *= sqrt(offset_sq) / np.linalg.norm(normal)
    return (midpoint + normal, midpoint - normal)


def azimuth(v: np.ndarray) -> float:
    return degrees(atan2(v[1], v[0]))


@cache
def fabrication(symbols: tuple[int, ...]) -> tuple[np.ndarray, np.ndarray]:
    """Mount both stock calibrations on exactly the same outside folds."""
    assert symbols[0] != 5 and symbols[-1] != 5
    r0 = ray(0, SEAM_ELEVATION)
    r4 = ray(180, SEAM_ELEVATION)
    e = radians(SEAM_ELEVATION)
    front_axes = (np.array([0, 1, 0]), np.array([-sin(e), 0, cos(e)]))
    rear_axes = (np.array([0, 1, 0]), np.array([sin(e), 0, cos(e)]))
    tilt = radians(SURVEY_TILT)

    def choices(base, axes, pitch):
        theta = tau * pitch / 32
        return [
            cos(theta) * base + sin(theta) * (cos(phi) * axes[0] + sin(phi) * axes[1])
            for degrees_phi in range(-66, 67, 4)
            for phi in (radians(degrees_phi),)
        ]

    def center(left, right, wide):
        pitches = tuple(wide if s == 5 else s for s in symbols)
        for mid in at_distances(left, right, pitches[1], pitches[2]):
            course = np.array([r0, left, mid, right, r4])
            if np.min(np.diff([azimuth(r) for r in course])) <= 12:
                continue
            flat = course[:, :2].copy()
            flat[:, 1] = flat[:, 1] * cos(tilt) - course[:, 2] * sin(tilt)
            # The actual hub is the screen origin. Allow the two mounting rays
            # to extend slightly upslope in the oblique survey, but preserve
            # a strict cyclic order of visible faces.
            areas = [float(p[0] * q[1] - p[1] * q[0]) for p, q in pairwise(flat)]
            if min(areas) <= 0.09:
                continue
            yield course, min(areas)

    best = None
    best_score = -1000.0
    for left in choices(r0, front_axes, symbols[0]):
        for right in choices(r4, rear_axes, symbols[3]):
            for standard, a in center(left, right, 5):
                for alternate, b in center(left, right, 6):
                    # Discourage strongly lifted middle vertices and leave a
                    # generous visual witness on both exposed outer faces.
                    score = (
                        min(a, b) - (abs(standard[2, 2]) + abs(alternate[2, 2])) * 0.045
                    )
                    if score > best_score:
                        best_score = score
                        best = (standard, alternate)
    if best is None:
        raise ValueError(f"No shared mounting for symbols {symbols}.")
    for course, wide in zip(best, (5, 6), strict=True):
        pitches = [wide if s == 5 else s for s in symbols]
        distances = [
            acos(np.clip(a @ b, -1.0, 1.0)) * 32 / tau for a, b in pairwise(course)
        ]
        if not np.allclose(distances, pitches, atol=1e-9, rtol=0):
            raise ValueError("Spherical construction failed its stock angle.")
    return best


def mounted(world: World, option: str) -> tuple[np.ndarray, np.ndarray]:
    index = ORDER.index(option)
    front = fabrication(world.front[index])[world.wide_pitch - 5]
    rear = fabrication(world.rear[KEYS.index(world.paired[index])])[
        world.wide_pitch - 5
    ].copy()
    rear[:, 1] *= -1
    return front * RADIUS_MM, rear * RADIUS_MM


def metric_audit() -> dict:
    worlds = {}
    for name, world in WORLDS.items():
        witnesses = {}
        for option in ORDER:
            a, b = mounted(world, option)
            assert np.allclose(a[[0, 4]], b[[0, 4]], atol=1e-10, rtol=0)
            assert np.all(a[1:4, 1] > 0) and np.all(b[1:4, 1] < 0)
            witness = {}
            for side, rays in (("front", a), ("rear", b)):
                dets = [
                    np.linalg.det(np.array([p, q, r]))
                    for p, q, r in zip(rays, rays[1:], rays[2:])
                ]
                witness[side] = {
                    "radial_endpoints_mm": rays.tolist(),
                    "face_angle_pitches": [
                        round(
                            acos(np.clip((p @ q) / RADIUS_MM**2, -1.0, 1.0)) * 32 / tau,
                            10,
                        )
                        for p, q in pairwise(rays)
                    ],
                    "minimum_xy_face_area_mm2": min(
                        abs(np.linalg.det(np.array([p[:2], q[:2]]))) / 2
                        for p, q in pairwise(rays)
                    ),
                    "nonplanar_triple_count": sum(
                        int(abs(value) > 1e-2) for value in dets
                    ),
                }
            witnesses[option] = witness
        worlds[name] = {
            "front": {k: list(p) for k, p in zip(ORDER, world.front, strict=True)},
            "rear": {k: list(p) for k, p in zip(KEYS, world.rear, strict=True)},
            "tool_detents": {"triangle": 3, "cross": 4, "diamond": world.wide_pitch},
            "mating_keys": dict(zip(ORDER, world.paired, strict=True)),
            "total_turn_pitches": world.totals(),
            "seam_detents": {k: list(world.seams(i)) for i, k in enumerate(ORDER)},
            "template_detents": list(world.template),
            "verdict": world.answer(),
            "witnesses": witnesses,
        }
    assert [item["verdict"] for item in worlds.values()] == [
        "BC",
        "B",
        "ABC",
        "AC",
        "B",
        "A",
    ]
    return worlds
