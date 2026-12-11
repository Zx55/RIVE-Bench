"""Create the exact integer source instance and independent option and omission checks."""

from __future__ import annotations

from fractions import Fraction
from math import ceil, floor, lcm
from typing import Any

Record = dict[str, Any]
Band = tuple[int, int]
LETTERS = "ABCD"


def around(x: float, r: float) -> Band:
    return floor(1000 * (x - r)), ceil(1000 * (x + r))


def intersection(a: Band, b: Band) -> Band:
    lower, upper = max(a[0], b[0]), min(a[1], b[1])
    if lower >= upper:
        raise ValueError("The source marks do not support their common row.")
    return lower, upper


def mean(values: list[float]) -> float:
    return sum(values) / len(values)


def source_fields(photos: Record) -> Record:
    result = {}
    for role, color, across, guards in (
        ("01", "red", 1, ((0.035, 0.036), (0.021, 0.019))),
        ("02", "blue", 0, ((0.018, 0.054), (0.019, 0.044))),
    ):
        stripe = []
        p = photos[role]
        for index, (cguard, zguard) in enumerate(guards):
            tips = p["endpoints_m"][f"{color}:{index}"]
            stripe.extend(
                (
                    around(mean([v[across] for v in tips]), cguard),
                    around(mean([v[2] for v in tips]), zguard),
                )
            )
        result[color] = stripe
    result["height"] = around(photos["03"]["height_stand"]["height_m"], 0.018)
    result["pairs"] = {}
    for role, labels in (("04", "AB"), ("05", "CD")):
        photo = photos[role]
        all_guards = photo["pixel_witnesses"]
        for label in labels:
            near, far = [photo["endpoints_m"][f"{label}:{k}"] for k in range(2)]
            near_x = []
            near_y = []
            far_x = []
            far_y = []
            for index in range(2):
                for number, points, across, depth in (
                    (0, near, near_x, near_y),
                    (1, far, far_x, far_y),
                ):
                    x, y, _ = points[index]
                    dx, dy = all_guards[f"{label}:{number}:{index}"][
                        "combined_flat_guard_m"
                    ]
                    across.append(around(x, dx + 0.002))
                    depth.append(around(y, dy + 0.002))
            # The rod and cap transfers share a vertical image fit. Complete
            # sleeves and the independent far-mount replicates bound this local
            # step, avoiding independent tangential floor-axis perturbations.
            near_height = around(
                near[0][2], {"A": 0.062, "B": 0.055, "C": 0.064, "D": 0.074}[label]
            )
            far_height = []
            measured = photo["cap_transfer"]["checks"][f"{label}:1"]
            dz = photo["cap_transfer"]["shared_same_view_offset_m"]
            for tip, mark in zip(far, measured, strict=True):
                inferred = mark["axial_cap_height_m"] - dz
                bounds = intersection(around(tip[2], 0.075), around(inferred, 0.054))
                far_height.append(bounds)
            if far[0][2] > far[1][2]:
                far_x.reverse()
                far_height.reverse()
            result["pairs"][label] = [
                *near_x,
                intersection(*near_y),
                near_height,
                *far_x,
                intersection(*far_y),
                *far_height,
            ]
    return result


def sub(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def add(a: Band, b: Band) -> Band:
    return a[0] + b[0], a[1] + b[1]


def mul(a: Band, b: Band) -> Band:
    products = [x * y for x in a for y in b]
    return min(products), max(products)


def stripe_at(s: list[Band], z: Band, edge: int) -> Band:
    c0, z0, c1, z1 = s
    t = (edge, edge)
    return add(mul(sub(c1, t), sub(z, z0)), mul(sub(c0, t), sub(z1, z)))


def option_guards(photo: Record) -> Record:
    height = photo["height"]
    eye = []
    checks = {}
    for stripe in ("blue", "red"):
        parts = photo[stripe]
        lower = next(
            i for i in range(0, -301, -1) if stripe_at(parts, height, i)[0] > 0
        )
        upper = next(i for i in range(0, 301) if stripe_at(parts, height, i)[1] < 0)
        eye.append((lower, upper))
        checks[stripe] = [
            stripe_at(parts, height, lower),
            stripe_at(parts, height, upper),
        ]
    eye.append(height)
    x, y, z = eye
    guards = {}
    for label, fields in photo["pairs"].items():
        left, right, y0, z0, x0, x1, y1, z1, z2 = fields
        depth = sub(y0, y)
        span = sub(y1, y0)
        rise = sub(z2, z1)
        width = sub(right, left)
        assert min(depth[0], span[0], rise[0], width[0]) > 0

        def at_height(edge: Band) -> Band:
            return add(mul(sub(z0, edge), depth), mul(sub(z0, z), span))

        low, high = at_height(z1), at_height(z2)

        def lateral(edge: Band) -> Band:
            ray = add(mul(sub(x, edge), span), mul(sub(x0, edge), depth))
            return add(mul(ray, rise), mul(sub(x1, x0), low))

        guards[label] = {
            "height_low": low,
            "height_high": high,
            "lateral_left": lateral(left),
            "lateral_right": lateral(right),
            "order": [depth, span, rise, width],
        }
    return {"eye_mm": eye, "plane_checks_mm2": checks, "options": guards}


def exact_worlds(worlds: Record) -> Record:
    def frac(number: float) -> Fraction:
        return Fraction(str(number)).limit_denominator(100000) * 1000

    output = {}
    for key, layout in worlds.items():
        stripes = {}
        for name, stripe in layout["stripes"].items():
            stripes[name] = [frac(v) for pair in stripe["planes"] for v in pair]
        h = frac(layout["height"])
        eye = []
        for name in ("blue", "red"):
            a, u, b, v = stripes[name]
            eye.append(a + (h - u) * (b - a) / (v - u))
        eye.append(h)
        pairs = {}
        for label, row in layout["pairs"].items():
            front = list(map(frac, row["front"]))
            x, y, depth, z, w = map(frac, row["back"])
            back = [x, y, depth, z, w] if z < w else [y, x, depth, w, z]
            pairs[label] = front + back
        output[key] = stripes | {"eye": eye, "pairs": pairs}
    scale = lcm(
        *(
            n.denominator
            for record in output.values()
            for entries in [
                record["red"],
                record["blue"],
                record["eye"],
                *record["pairs"].values(),
            ]
            for n in entries
        )
    )

    def integral(items: list[Fraction]) -> list[int]:
        return [int(x * scale) for x in items]

    return {
        k: {
            "scale": scale,
            "red": integral(w["red"]),
            "blue": integral(w["blue"]),
            "eye": integral(w["eye"]),
            "pairs": {label: integral(p) for label, p in w["pairs"].items()},
        }
        for k, w in output.items()
    }


def exact_option(eye: list[int], pair: list[int]) -> tuple[int, int, int, int]:
    ex, ey, ez = eye
    xl, xh, yf, zf, xa, xb, yb, za, zb = pair
    assert ey < yf < yb and xl < xh and za < zb
    h = Fraction(ez) + Fraction(yb - ey, yf - ey) * (zf - ez)
    f = Fraction(h - za, zb - za)
    x = Fraction(ex) + (xa + (xb - xa) * f - ex) * Fraction(yf - ey, yb - ey)
    n = Fraction(x - xl, xh - xl)
    return n.numerator, n.denominator, f.numerator, f.denominator


def syntax(value: int | list | tuple) -> str:
    if isinstance(value, int):
        return f"({value})" if value < 0 else str(value)
    return "⟨" + ", ".join(map(syntax, value)) + "⟩"


def options_at(prefix: str, record: Record) -> str:
    arms = "\n".join(
        f"    | {i} => {syntax(record[letter])}" for i, letter in enumerate(LETTERS)
    )
    return f"  pairs i := match i with\n{arms}\n"


def world_def(name: str, w: Record) -> str:
    basic = "\n".join(
        f"  {k} := {syntax(w[k])}" for k in ("scale", "red", "blue", "eye")
    )
    return f"def {name} : World where\n{basic}\n{options_at(name, w['pairs'])}"


def source_def(bars: Record) -> str:
    basic = "\n".join(f"  {k} := {syntax(bars[k])}" for k in ("red", "blue", "height"))
    return f"def seen : Source where\n{basic}\n{options_at('seen', bars['pairs'])}"


def claim(name: str, head: str, proof: str) -> str:
    return f"theorem {name} {head} := by\n{proof}\n#print axioms {name}\n"


def render_instance(
    photos: Record,
    worlds: Record,
    selected: str = "base",
    answer: str = "BD",
    include_omissions: bool = True,
) -> tuple[str, Record]:
    bands = source_fields(photos)
    guards = option_guards(bands)
    exact = exact_worlds(worlds)
    eye = guards["eye_mm"]
    source = [
        x
        for x in [
            source_def(bands),
            *(
                world_def("nominal" if k == "base" else "other" + k, w)
                for k, w in exact.items()
            ),
        ]
    ]
    source.append(f"def eyeSource : EyeBand := {syntax(eye)}\n")
    h = "(w : World) (h : w.fits seen)"
    source.append(
        claim(
            "source_eye",
            f"{h} : eyeSource.contains w.scale w.eye",
            """  refine ⟨?_, ?_, h.2.2.2.1⟩
  · exact stripeBracket h.1.1 h.2.2.1 h.2.2.2.1 h.1.2.2.1 h.1.2.2.2.2 (by decide) (by decide)
  · exact stripeBracket h.1.1 h.2.1 h.2.2.2.1 h.1.2.1 h.1.2.2.2.1 (by decide) (by decide)""",
        )
    )
    world_name = "nominal" if selected == "base" else f"other{selected}"
    source.append(claim("nominal_fits", f": {world_name}.fits seen", "  decide"))
    for i, label in enumerate(LETTERS):
        name = label.lower()
        r = guards["options"][label]
        source.append(
            claim(
                f"positive_depth_{name}",
                f"{h} : (w.pairs {i}).ordered w.eye",
                f"  exact orderedOfBands h.1.1 (h.2.2.2.2 {i}) (source_eye w h) (by decide) (by decide) (by decide) (by decide)",
            )
        )
        source.append(
            claim(
                f"positive_denominators_{name}",
                f"{h} : 0 < ((w.pairs {i}).nearY - w.eye.y) * ((w.pairs {i}).farZ1 - (w.pairs {i}).farZ0) ∧\n"
                f"  0 < ((w.pairs {i}).farY - w.eye.y) * ((w.pairs {i}).farZ1 - (w.pairs {i}).farZ0) ∧\n"
                f"  0 < (w.pairs {i}).nearR - (w.pairs {i}).nearL",
                f"  exact positiveDenominators (positive_depth_{name} w h)",
            )
        )
        if label in answer:
            assert r["height_low"][0] > 0 and r["height_high"][1] < 0, (label, r)
            assert r["lateral_left"][0] > 0 and r["lateral_right"][1] < 0, (label, r)
            source.append(
                claim(
                    f"stage_sightbank_option_{name}",
                    f"{h} : (w.pairs {i}).crosses w.eye",
                    f"  exact crossingOfBands h.1.1 (h.2.2.2.2 {i}) (source_eye w h) (positive_depth_{name} w h)\n"
                    "    (by decide) (by decide) (by decide) (by decide)",
                )
            )
            source.append(
                claim(
                    f"projected_interior_{name}",
                    f"{h} : InteriorWitness (w.pairs {i}) w.eye",
                    f"  exact interiorWitness (stage_sightbank_option_{name} w h)",
                )
            )
        else:
            below = r["height_low"][1] < 0
            key = "height_low" if below else "lateral_left"
            assert r[key][1] < 0, (label, r)
            guard = (
                f"heightEdge (w.pairs {i}) w.eye (w.pairs {i}).farZ0"
                if below
                else (f"lateralEdge (w.pairs {i}) w.eye (w.pairs {i}).nearL")
            )
            lemma = "rejectBelow" if below else "rejectLeft"
            source.append(
                claim(
                    f"signed_exclusion_{name}",
                    f"{h} : {guard} < 0",
                    f"  exact {lemma} h.1.1 (h.2.2.2.2 {i}) (source_eye w h) (by decide)",
                )
            )
            source.append(
                claim(
                    f"stage_sightbank_option_{name}",
                    f"{h} : ¬ (w.pairs {i}).crosses w.eye",
                    f"  intro crossing\n  have impossible := signed_exclusion_{name} w h\n  have hside := crossing.2{'.1' if below else '.2.2.1'}\n  omega",
                )
            )
    outcomes = {}
    for k, w in exact.items():
        name = "nominal" if k == "base" else "other" + k
        if not include_omissions and k != selected:
            continue
        answers = ""
        source.append(
            claim(
                f"{name}_feasible", f": {name}.payload ∧ {name}.accessible", "  decide"
            )
        )
        if k != "base":
            source.append(
                claim(
                    f"retention_{k}", f": Retains {int(k)} nominal {name}", "  decide"
                )
            )
        for i, label in enumerate(LETTERS):
            u, ud, v, vd = exact_option(w["eye"], w["pairs"][label])
            accepted = 0 < u < ud and 0 < v < vd
            outcome = f"({name}.pairs {i}).crosses {name}.eye"
            if accepted:
                answers += label
                source.append(
                    claim(
                        f"{name}_{label.lower()}_same_ray",
                        f": SameRay ({name}.pairs {i}) {name}.eye {u} {ud} {v} {vd}",
                        "  decide",
                    )
                )
            else:
                outcome = f"¬ ({outcome})"
            source.append(
                claim(f"{name}_{label.lower()}_option", f": {outcome}", "  decide")
            )
        outcomes[k] = answers
    assert outcomes[selected] == answer
    if include_omissions:
        assert outcomes == {
            "base": "BD",
            "01": "AB",
            "02": "ABD",
            "03": "D",
            "04": "D",
            "05": "B",
        }
    return (
        "import Proof\n\nopen Sightbank\n\n" + "\n".join(source),
        {
            "observed_bands_mm": bands,
            "guards": guards,
            "exact_worlds": exact,
            "outcomes": outcomes,
        },
    )
