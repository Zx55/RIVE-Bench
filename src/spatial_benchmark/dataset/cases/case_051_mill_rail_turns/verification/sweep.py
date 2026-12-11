"""Exact finite angular guards independent of the authored verdict."""

from fractions import Fraction as Q
from math import atan, ceil, cos, degrees, floor, inf, pi, sin, tan

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_051_mill_rail_turns.geometry import capacity

DEN = 1000000
CELLS = 256
MM = 1000
EDGE = 0.019
CUT = 0.032
SPAN = 0.023
RADIUS = 0.0018
ARM = 0.026


def trig(n: Q) -> tuple[Q, Q]:
    k = 1 + n * n
    return (1 - n * n) / k, 2 * n / k


def cells() -> list[list[int]]:
    values = []
    for i in range(CELLS):
        c = trig(Q(i, CELLS))[0]
        s = trig(Q(i + 1, CELLS))[1]
        values.append([DEN, floor(DEN / c), floor(DEN / s), floor(DEN / max(c, s))])
    return values


def bounds(reading: Record) -> Record:
    def pad(x: float, delta: float) -> list[int]:
        return [floor((x - delta) * MM), ceil((x + delta) * MM)]

    out = {
        "length": pad(reading["axis_m"], SPAN),
        "radius": pad(reading["radius_m"], RADIUS),
        "lanes": {},
    }
    for key, lane in reading["lanes"].items():
        cut = lane["clip_intercepts_m"]
        out["lanes"][key] = [
            *[pad(a, EDGE) for a in lane["widths_m"]],
            [0, 0]
            if cut == [0.0, 0.0]
            else [max(0, pad(min(cut), CUT)[0]), pad(max(cut), CUT)[1]],
            pad(lane["arm_m"], ARM),
        ]
    return out


def length_probe(a: int, b: int, c: int, t: Q) -> Q:
    x, y = trig(t)
    return a / x + b / y + c / max(x, y)


def path_sample(a: float, b: float, c: float, m: float, length: float) -> list[Record]:
    marks = []
    for j in range(17):
        theta = pi * j / 32
        u = (cos(theta), -sin(theta))
        normal = (-u[1], u[0])
        k = -c * min(normal)
        p = tuple(k * a for a in normal)
        lo, hi = -inf, inf
        for z, d, w in zip(p, u, (a, b), strict=True):
            if abs(d) < 1e-10:
                if not -m - 1e-9 < z < w + 1e-9:
                    raise ValueError(
                        "Horizontal or vertical endpoint has no safe line."
                    )
                continue
            q, Q_ = sorted(((-m - z) / d, (w - z) / d))
            lo, hi = max(lo, q), min(hi, Q_)
        if not hi - lo > length:
            raise ValueError(
                "Clipping to the finite mouths does not preserve the path."
            )
        pts = [
            [q + v * ((hi + lo + sign * length) / 2) for q, v in zip(p, u, strict=True)]
            for sign in (-1, 1)
        ]
        marks.append(
            {
                "degrees": degrees(theta),
                "endpoints_mm": pts,
                "remaining_chord_mm": hi - lo - length,
            }
        )
    return marks


def classify(e: Record) -> Record:
    lo, L = e["length"]
    r, hi_r = e["radius"]
    parts = {}
    for key, (a, b, c, m) in e["lanes"].items():
        low = [a[0] - 40, b[0] - 40, c[0]]
        hi = [a[1], b[1], c[1]]
        lower = min(
            sum(v * p for v, p in zip(low, g[1:], strict=True)) for g in cells()
        )
        clearance = lower - L * DEN
        if (
            min(*low[:2], lo) > 0
            and r >= 0
            and hi_r <= 16
            and c[0] >= 0
            and clearance > 0
        ):
            arm = m[0] - 20
            if max(*hi[:2]) - 40 + c[1] >= arm or L + c[1] >= arm:
                raise ValueError(f"Not enough conservative staging length for {key}.")
            parts[key] = {
                "passes": True,
                "signed_axis_margin_m": clearance / DEN / MM,
                "wall_clearance_m": (20 - hi_r) / MM,
                "finite_path_samples": path_sample(*low, arm, L),
            }
        else:
            _, theta = capacity(*hi)
            t = Q(tan(theta / 2)).limit_denominator(62)
            obstruction = lo - length_probe(*hi, t)
            other = min(200 * lo - 283 * (hi[0] + hi[2]), 200 * lo - 283 * hi[1])
            if not obstruction > 0 or other <= 0:
                raise ValueError(
                    f"Measurement bands fail to distinguish {key}: clockwise {clearance / DEN}, {float(obstruction)}, opposite {other / 200}."
                )
            parts[key] = {
                "passes": False,
                "signed_axis_margin_m": -float(obstruction) / MM,
                "clockwise_half_angle": [t.numerator, t.denominator],
                "other_45_axis_margin_m": other / 200 / MM,
                "blocking_clockwise_deg": degrees(2 * atan(float(t))),
            }
    answer = "".join(k for k, row in parts.items() if row["passes"])
    if not answer:
        raise ValueError("Every photographed world must permit a turn.")
    return {"bounds_mm": e, "answer": answer, "options": parts}
