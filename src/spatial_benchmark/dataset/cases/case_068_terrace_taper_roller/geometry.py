"""The exact rolled generator and conservative position and radius guards."""

from dataclasses import dataclass
from math import asin, atan2, cos, degrees, hypot, pi, radians, sin, tau

OPTIONS = {name: f"Painted patch {name}" for name in "ABCD"}
QUESTION = (
    "Start the tapered roller with its painted seam on the ground as shown. "
    "Let it roll on its side without sliding or reversing, in the indicated sense. "
    "Which marked patches does the ground-contact point on the small brass rim "
    "enter before the seam completes its first return to the ground? Select all "
    "that apply. One or more may be correct."
)
CORE = (1, 2, 3, 4, 5)
RADIAL_ERROR = 0.015
AXIAL_ERROR = 0.01875
FLOOR_ERROR = 0.023
PATCH_ERROR = 0.008


@dataclass(frozen=True)
class Patch:
    x: float
    y: float
    radius: float


def orbital_point(radius: float, advance: float) -> tuple[float, float]:
    return radius * (cos(advance) - 1), radius * sin(advance)


def on_base(angle: float, patch_radius: float) -> Patch:
    return Patch(*orbital_point(1.82, radians(angle)), patch_radius)


PATCHES = {
    "A": on_base(171, 0.255),
    "B": on_base(110, 0.28),
    "C": Patch(-1.858, 1.333, 0.24),
    "D": on_base(-63, 0.292),
}


@dataclass(frozen=True)
class World:
    small: float = 0.70
    large: float = 1.20
    span: float = 1.20
    sense: int = 1
    moved: bool = False

    def patches(self: "World") -> dict[str, Patch]:
        return PATCHES | ({"A": on_base(38, 0.255)} if self.moved else {})

    def slip_free(self: "World") -> tuple[float, float, float]:
        rise = self.large - self.small
        slant = hypot(rise, self.span)
        fraction = rise / slant
        return self.small / fraction, tau * fraction, slant


WORLDS = {
    "base": World(),
    "1": World(small=0.615),
    "2": World(large=1.38),
    "3": World(span=0.87),
    "4": World(sense=-1),
    "5": World(moved=True),
}


def ranges(w: World) -> tuple[tuple[float, float], tuple[float, float]]:
    rise = w.large - w.small
    small = rise - 2 * RADIAL_ERROR
    large = rise + 2 * RADIAL_ERROR
    f_lo = small / hypot(small, w.span + AXIAL_ERROR)
    f_hi = large / hypot(large, w.span - AXIAL_ERROR)
    return ((w.small - RADIAL_ERROR) / f_hi, (w.small + RADIAL_ERROR) / f_lo), (
        tau * f_lo,
        tau * f_hi,
    )


def minimum_distance(w: World, p: Patch) -> float:
    rho, advance, _ = w.slip_free()
    y = w.sense * p.y
    angle = atan2(y, p.x + rho) % tau
    x_e, y_e = orbital_point(rho, advance)
    if angle > advance:
        return min(hypot(p.x, y), hypot(p.x - x_e, y - y_e))
    return abs(hypot(p.x + rho, y) - rho)


def classify(w: World, p: Patch) -> dict:
    (lo, hi), (lower_bearing, upper_bearing) = ranges(w)
    x, y = p.x, w.sense * p.y
    pad_lo, pad_hi = p.radius - PATCH_ERROR, p.radius + PATCH_ERROR
    z_low = hypot(x + hi, y) - hi - FLOOR_ERROR
    z_high = hypot(x + lo, y) - lo + FLOOR_ERROR
    # Distance from a patch center to its circle, minus circle radius, is
    # monotone nonincreasing as both virtual apex and radius move together.
    distances = [hypot(x + r, y) for r in (lo, hi)]
    closest = hypot(x + min(hi, max(lo, -x)), y)
    theta = [atan2(y, x + r) % tau for r in (lo, hi)]
    extent = pad_hi + FLOOR_ERROR
    angular_pad = asin(min(1.0, extent / closest))
    lowest = hi * sin(upper_bearing) if upper_bearing > pi else 0
    guards = {
        "inside_radial_band_m": pad_lo - max(abs(z_low), abs(z_high)),
        "outer_reject_m": z_low - pad_hi,
        "inner_reject_m": -pad_hi - z_high,
        "opposite_half_reject_m": lowest - (y + extent),
        "after_return_reject_deg": degrees(
            min(
                min(theta) - angular_pad - upper_bearing,
                tau - max(theta) - angular_pad,
            )
        ),
        "center_bearing_before_return_deg": degrees(
            lower_bearing - max(theta) - asin(min(1.0, FLOOR_ERROR / closest))
        ),
        "center_bearing_ahead_deg": degrees(
            min(theta) - asin(min(1.0, FLOOR_ERROR / closest))
        ),
    }
    allowed = all(
        guards[k] > 0
        for k in (
            "inside_radial_band_m",
            "center_bearing_before_return_deg",
            "center_bearing_ahead_deg",
        )
    )
    excluded = any(
        guards[k] > 0
        for k in (
            "outer_reject_m",
            "inner_reject_m",
            "opposite_half_reject_m",
            "after_return_reject_deg",
        )
    )
    exact = p.radius - minimum_distance(w, p)
    assert not (allowed and excluded)
    assert allowed or excluded, guards
    assert allowed == (exact > 0)
    return {
        "part_of_roll": allowed,
        "exact_signed_clearance_m": exact,
        "candidate_angles_deg": [degrees(min(theta)), degrees(max(theta))],
        "distances_at_radius_limits_m": distances,
        "guards": guards,
    }


def audit() -> dict:
    worlds = {}
    for data, w in WORLDS.items():
        r, a, s = w.slip_free()
        radii, angles = ranges(w)
        assert angles[1] < 3 * tau / 4
        verdict = {name: classify(w, p) for name, p in w.patches().items()}
        worlds[data] = {
            "radius_small_m": w.small,
            "radius_large_m": w.large,
            "axle_span_m": w.span,
            "slant_between_rims_m": s,
            "virtual_apex_x_m": -r,
            "orbit_radius_m": r,
            "radius_bounds_m": list(radii),
            "first_material_return_deg": degrees(a),
            "return_bounds_deg": list(map(degrees, angles)),
            "roll_sense": w.sense,
            "patches": {k: vars(p) for k, p in w.patches().items()},
            "choices": verdict,
            "answer": "".join(k for k, v in verdict.items() if v["part_of_roll"]),
        }
    assert [item["answer"] for item in worlds.values()] == [
        "B",
        "C",
        "C",
        "C",
        "D",
        "AB",
    ]
    return worlds
