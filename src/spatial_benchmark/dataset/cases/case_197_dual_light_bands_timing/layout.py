"""Two independently driven transversely sliding light apertures."""

from fractions import Fraction as Q

from spatial_benchmark.dataset.authoring.optics_survey import (
    LIGHT,
    SHADOW,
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

CASE_ID = "dual_light_bands_timing"
GEOMETRIC_NAMES = (
    "gate",
    "wall",
    "l0",
    "l1",
    "lNext",
    "r0",
    "r1",
    "rNext",
    "stop",
    "A0",
    "A1",
    "B0",
    "B1",
    "C0",
    "C1",
    "D0",
    "D1",
)
COMMON = (16, 32, -8, 0, 4, 7, 13, 4, 12, 4, 8, -4, 1, 11, 18, -1, 16)
CORE = [1, 2, 3]
OPTIONS = {c: f"Strip {c}" for c in "ABCD"}


def windows(w, c, *, center_only=False):
    d = Q(w["wall"], w["gate"])
    lo, hi = w[c + "0"], w[c + "1"]
    if center_only:
        lo = hi = Q(lo + hi, 2)
    left_center, right_center = (Q(w[k + "0"] + w[k + "1"], 2) for k in "lr")
    v = d * (w["lNext"] - left_center) / 2
    u = d * (right_center - w["rNext"]) / 2
    beginning = max(0, (hi - d * w["l1"]) / v, (d * w["r0"] - lo) / u)
    end = min(Q(w["stop"], 4), (lo - d * w["l0"]) / v, (d * w["r1"] - hi) / u)
    return beginning, end


def answer(w):
    return "".join(c for c in "ABCD" if (x := windows(w, c))[0] < x[1])


def distances(w):
    s = OpticalSurvey(
        "Shared beam bench", (-2, 10, 0, 6), x_ticks=4, y_ticks=4, theme="slate"
    )
    for slot, y, col in (("Amber", 1.72, BRASS), ("Blue", 4.07, STEEL)):
        s.rail((-4, round(y * 4)), (35, round(y * 4)), WOOD, width=0.16)
        for x, label in (
            (0, "Emitter"),
            (w["gate"] / 4, "Shutter"),
            (w["wall"] / 4, "Wall"),
        ):
            dims = (0.33, 0.64) if label == "Shutter" else (0.47, 0.86)
            s.rect((x, y), dims, col if label == "Emitter" else SHADOW, height=0.38)
            s.text((x, y + 0.58), label, size=0.22)
        s.text((-0.49, y - 0.83), slot, size=0.25)
    for k, c in (("gate", RUST), ("wall", TEAL)):
        s.witness(
            k,
            (w[k], 3),
            x=k,
            color=c,
            label="Slot plane" if k == "gate" else "Receiving wall",
        )
    s.witness("lamp_zero", (0, 3), color=LIGHT, label="Lamp plane")
    return s.plate


def drives(w):
    s = OpticalSurvey(
        "Installed shutter drives", (-3, 6, 0, 9), x_ticks=4, y_ticks=4, theme="linen"
    )
    for j, k, col, title in (
        (0, "l", RUST, "AMBER DRIVE"),
        (1, "r", TEAL, "BLUE DRIVE"),
    ):
        y = 6 + j * 14
        s.rail((-10, y), (22, y), STEEL, width=0.21)
        lo, hi = w[k + "0"], w[k + "1"]
        center = (lo + hi) / 2
        s.rect(
            (center / 4, y / 4), (abs(hi - lo) / 4 + 0.58, 1.28), SHADOW, height=0.39
        )
        s.rect(
            (center / 4, y / 4),
            (abs(hi - lo) / 4, 0.71),
            LIGHT,
            height=0.045,
            foot=0.635,
        )
        s.witness(k + "0", (lo, y), x=k + "0", color=col)
        s.witness(k + "1", (hi, y), x=k + "1", color=col)
        s.witness(title, (int(center), y - 4), color=col, label=title)
        s.arrow((center / 4, (y + 6) / 4), (w[k + "Next"] / 4, (y + 6) / 4), col)
        s.witness(
            k + "Next",
            (w[k + "Next"], y + 6),
            x=k + "Next",
            color=IVORY,
            label="after 2 s",
        )
    s.rail((0, 31), (16, 31), WOOD)
    s.text((0, 8.27), "0 s", size=0.23)
    s.witness("stop", (w["stop"], 31), x="stop", color=RUST, label="Shared stop (s)")
    return s.plate


def strips(w):
    s = OpticalSurvey(
        "Survey of four full strips",
        (-2, 6, 0, 8),
        x_ticks=4,
        y_ticks=4,
        theme="limestone",
    )
    for i, (c, col) in enumerate(zip("ABCD", (TEAL, RUST, STEEL, BRASS), strict=True)):
        lo, hi = w[c + "0"], w[c + "1"]
        center = (lo + hi) / 8
        row = 5 + 7 * i
        s.rect((center, row / 4), ((hi - lo) / 4, 0.15), col, height=0.045)
        s.interval(c, lo, hi, row, axis="x", color=col, label=f"Strip {c}")
    return s.plate


def geometry():
    b = dict(zip(GEOMETRIC_NAMES, COMMON, strict=True))
    worlds = {"base": b, "twin": b | {"r0": -1, "r1": 5, "rNext": -4}}
    return layout(
        GEOMETRIC_NAMES,
        worlds,
        lambda v: [
            distances(worlds[v]),
            drives(worlds[v]),
            strips(worlds[v]),
            spare_plate(
                "Maintenance compartment", "Stored test light", fixture="housing"
            ),
        ],
        answer,
    ) | {"core": CORE}
