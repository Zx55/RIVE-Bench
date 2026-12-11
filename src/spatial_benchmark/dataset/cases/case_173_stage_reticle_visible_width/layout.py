"""Measured geometry and physical observations for Stage reticle visible width."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.mechanical_register import foil

from fractions import Fraction
from spatial_benchmark.dataset.authoring.room_survey import BRASS, STEEL, TEAL, WOOD
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import PAINT

CASE_ID = "stage_reticle_visible_width"
PERMUTATION = "CBAD"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Banner {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "CBAD", strict=True)
}

State = dict[str, int]
BASE = dict(
    loA=-7,
    hiA=7,
    depA=10,
    loB=-12,
    hiB=7,
    depB=20,
    loC=-30,
    hiC=5,
    depC=30,
    loD=-18,
    hiD=18,
    depD=20,
    windowLo=-8,
    windowHi=8,
    windowDep=10,
    reticle=15,
    panelLo=-1,
    panelHi=1,
    panelDep=5,
)
TWIN = BASE | {"panelLo": 2, "panelHi": 4}
CONTROL_WORLDS = {
    "omit_view_1": BASE | {"hiB": 15},
    "omit_view_2": BASE | {"windowLo": -12},
    "omit_view_3": TWIN,
}


def project(s: State, lo: str, hi: str, d: str) -> tuple[Fraction, Fraction]:
    return Fraction(10 * s[lo], s[d]), Fraction(10 * s[hi], s[d])


def solve(s: State) -> str:
    w, z = project(s, "windowLo", "windowHi", "windowDep")
    p, r = project(s, "panelLo", "panelHi", "panelDep")
    chosen = []
    for c in "ABCD":
        a, b = project(s, "lo" + c, "hi" + c, "dep" + c)
        t, u = max(a, w), min(b, z)
        span = max(0, u - t) - max(0, min(u, r) - max(t, p))
        if span > Fraction(s["reticle"], 2):
            chosen.append(c)
    return "".join(chosen)


def banner_bank(s: State) -> Plate:
    view = Survey(
        "Banner tracks from a shared booth origin",
        (-17.0, 12.1, -1.35, 17.0),
        theme="linen",
    )
    view.axis("x", -32, 20, values_per_tick=2)
    view.axis("y", 0, 32, values_per_tick=2)
    view.mark("eye", (0, 0), label="BOOTH ZERO", color=BRASS)
    for i, (c, color) in enumerate(zip("ABCD", PAINT, strict=False)):
        a, b, y = (s[k + c] / 2 for k in ("lo", "hi", "dep"))
        # Same-depth alternatives share a ruler but sit in separate comparison slots.
        draw_y = y + (0.66 if c == "D" else 0.0)
        view.rect(((a + b) / 2, draw_y), (b - a, 0.60), color, height=0.25)
        view.text(
            ((a + b) / 2, draw_y), f"BANNER {FIXTURE_LABELS[c]}", size=0.28, z=0.53
        )
        for name, x in (("lo", a), ("hi", b)):
            tag = name + c
            view.mark(tag, (x, draw_y), z=0.54)
            view.read(tag, tag, "x", s[tag], ticks=2)
        tag = "dep" + c
        xx = 8.65 + 0.55 * i
        view.mark(
            tag,
            (xx, y),
            color=BRASS,
            z=0.52,
            label=FIXTURE_LABELS[c],
            label_offset=(0.0, 0.35 + 0.14 * (i % 2)),
        )
        view.read(tag, tag, "y", s[tag], ticks=2)
    return view.plate


def booth(s: State, part: str) -> Plate:
    window = part == "window"
    view = Survey(
        "Booth window and reticle" if window else "Suspended panel on booth cradle",
        (-7.2, 7.3, -1.25, 11.2 if window else 7.15),
        theme="clay" if window else "slate",
    )
    view.axis("x", -12, 12, values_per_tick=2)
    view.axis("y", 0, 22 if window else 13, values_per_tick=2)
    tagA, tagB, tagD = (part + t for t in ("Lo", "Hi", "Dep"))
    lo, hi, y = (s[tag] / 2 for tag in (tagA, tagB, tagD))
    if window:
        for pos1, pos2 in ((-6.4, lo), (hi, 6.4)):
            view.rect(((pos1 + pos2) / 2, y), (pos2 - pos1, 0.54), STEEL, height=0.47)
        ret = s["reticle"] / 2
        view.rect(((ret - 4) / 2 - 2, 10.0), (ret, 0.38), TEAL, height=0.22)
        view.text(
            (-1.5, 10.48), "RETICLE CALIBRATION STRIP / REMOVE FOR TEST", size=0.29
        )
        view.mark("reticle", (ret - 4, 10), color=BRASS, z=0.53)
        view.read("reticle", "reticle", "x", s["reticle"] - 8, ticks=2)
        view.plate.measurements["reticle"]["start"] += 8
    else:
        view.rect(((lo + hi) / 2, y), (hi - lo, 0.62), WOOD, height=0.43)
        view.rect(((lo + hi) / 2, y + 0.56), (0.72, 0.34), STEEL, height=0.52)
        view.text((0, 5.43), "LATCHED CENTRAL SHADE")
    for tag, x in ((tagA, lo), (tagB, hi)):
        view.mark(tag, (x, y), z=0.72)
        view.read(tag, tag, "x", s[tag], ticks=2)
    view.mark(tagD, (5.73, y), color=BRASS, z=0.74)
    view.read(tagD, tagD, "y", s[tagD], ticks=2)
    view.mark("eye", (0, 0), color=BRASS, label="BOOTH MARK")
    return view.plate


def plates(s: State) -> list[Plate]:
    return [
        banner_bank(s),
        booth(s, "window"),
        booth(s, "panel"),
        foil(
            "Shade on the right maintenance cradle",
            identity="PARKED HOLDER / OPEN LATCH",
            shape="fork",
            span=7.4,
            offsets=(0.8, 3.1),
            theme=1,
        ),
    ]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
