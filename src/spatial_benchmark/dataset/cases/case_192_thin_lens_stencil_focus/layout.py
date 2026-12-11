"""Visible bench spacings and the projected calibration card of a thin optical lens."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.optics_survey import (
    LIGHT,
    SHADOW,
    SILVER,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import layout

CASE_ID = "thin_lens_stencil_focus"
CORE = [1, 2, 3]
GEOMETRIC_NAMES = (
    "calObject",
    "calImage",
    "object",
    "stencil",
    "A0",
    "A1",
    "Ah",
    "B0",
    "B1",
    "Bh",
    "C0",
    "C1",
    "Ch",
    "D0",
    "D1",
    "Dh",
)
VALUES = (-24, 12, -18, 6, 8, 10, 4, 12, 16, 8, 12, 18, 3, 17, 20, 8)
OPTIONS = {c: f"Screen {c}" for c in "ABCD"}


def optical_quantities(w):
    cal_source, cal_receiver, obj, size = [Q(abs(w[k]), 2) for k in GEOMETRIC_NAMES[:4]]
    focal = cal_source * cal_receiver / (cal_source + cal_receiver)
    position = obj * focal / (obj - focal)
    return position, size * position / obj


def decision(w):
    position, size = optical_quantities(w)
    return "".join(
        c
        for c in "ABCD"
        if w[c + "0"] < position * 2 < w[c + "1"] and size * 2 < w[c + "h"]
    )


def lens(s, axis):
    s.rail((0, 0), (0, axis[-1]), STEEL, width=0.32)
    for y in (0.7, 2.1, 3.5):
        s.accent((0, y), SILVER, radius=0.27)
    s.text((0, 4.05), "Lens center", size=0.23)


def glyph(s, x, z, scale, color, direction):
    for i, (y, u, length) in enumerate(
        ((0.0, 0.0, 1.0), (0.25, 0.43, 0.52), (0.17, 0.02, 0.65))
    ):
        if i == 0:
            s.rect((x, z), (0.17 * scale, scale), color, height=0.04, foot=0.55)
        else:
            s.rect(
                (x + direction * y * scale, z + direction * u * scale),
                (0.15 * scale, length * scale),
                color,
                height=0.04,
                foot=0.55,
            )


def calibration(w):
    s = OpticalSurvey(
        "Calibration bench", (-14, 8, 0, 5), x_ticks=2, y_ticks=2, theme="slate"
    )
    s.rail((-27, 4), (15, 4), WOOD, width=0.43)
    lens(s, (0, 8))
    for name, pos, col, title, direction in (
        ("calObject", w["calObject"], IVORY, "Reference stencil", 1),
        ("calImage", w["calImage"], LIGHT, "Focused card", -1),
    ):
        body = (pos / 2, 2.05)
        s.rect(body, (1.9, 2.22), STEEL, height=0.40)
        s.rect(
            body, (1.58, 1.83), BRASS if direction < 0 else RUST, height=0.05, foot=0.46
        )
        glyph(
            s,
            *body,
            0.98 if direction > 0 else 0.98 * Q(w["calImage"], abs(w["calObject"])),
            col,
            direction,
        )
        s.witness(
            name, (pos, 2), x=name, color=TEAL if direction < 0 else RUST, label=title
        )
        # The negative signed original is distinguished from the positive measured distance in geometry.
    return s.plate


def actual(w):
    s = OpticalSurvey(
        "Backlit test stencil", (-12, 3, 0, 6), x_ticks=2, y_ticks=2, theme="linen"
    )
    s.rail((-23, 6), (5, 6), WOOD, width=0.36)
    lens(s, (0, 8))
    s.rect((-9, 3), (1.86, 3.42), SHADOW, height=0.37)
    s.rect((-9, 3), (1.65, 3.0), LIGHT, height=0.04, foot=0.65)
    s.rect((-9, 3), (0.90, 0.41), STEEL, height=0.06, foot=0.71)
    s.witness("object", (w["object"], 2), x="object", color=TEAL, label="Stencil axis")
    s.witness(
        "stencil",
        (w["stencil"], 9),
        x="stencil",
        color=RUST,
        label="Usable stencil span",
        z=0.88,
    )
    s.rail((0, 9), (w["stencil"], 9), IVORY, width=0.12)
    return s.plate


def candidates(w):
    s = OpticalSurvey(
        "Screen stops and full usable widths",
        (0, 12, 0, 9),
        x_ticks=2,
        y_ticks=2,
        theme="limestone",
    )
    for i, (c, color) in enumerate(
        zip("ABCD", (TEAL, RUST, STEEL, BRASS), strict=True)
    ):
        y = 2 + 4 * i
        lo, hi = w[c + "0"], w[c + "1"]
        s.interval(c, lo, hi, y, axis="x", color=color, label=f"{c} rail")
        s.rail((0, y), (w[c + "h"], y), color, width=0.29)
        s.witness(c + "h", (w[c + "h"], y), x=c + "h", color=IVORY, label=f"{c} width")
    return s.plate


def geometry():
    b = dict(zip(GEOMETRIC_NAMES, VALUES, strict=True))
    states = {"base": b, "twin": b | {"calImage": 8}}

    def blocks(v):
        w = states[v]
        first = calibration(w)
        return [
            first,
            actual(w),
            candidates(w),
            spare_plate("Service frame", "Spare frame", fixture="lens"),
        ]

    measured_names = list(GEOMETRIC_NAMES)
    return layout(tuple(measured_names), states, blocks, decision) | {"core": CORE}
