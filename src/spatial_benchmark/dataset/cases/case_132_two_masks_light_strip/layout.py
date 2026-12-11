"""Authored geometry for light strip through two masks."""

from fractions import Fraction as F

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    LIGHT,
    STEEL,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "two_masks_light_strip"
TITLE = "Light strip through two masks"
QUERY = "optics_two_masks_light_strip"
QUESTION = "Which receiver strips can be lit along their whole length? Each lit point needs a straight ray from some point on the light strip, through one opening in each thin, opaque mask. Select all that apply."
OPTIONS = {c: "Strip" + " " + c for c in "ABCD"}
BASE = {
    "sx": 0,
    "nx": 4,
    "fx": 8,
    "rx": 12,
    "src0": -2,
    "src1": 2,
    "n0": -6,
    "n1": -2,
    "n2": 2,
    "n3": 7,
    "f0": -5,
    "f1": -1,
    "f2": 4,
    "f3": 8,
    "A0": -5,
    "A1": -4,
    "B0": 6,
    "B1": 7,
    "C0": -1,
    "C1": 0,
    "D0": 10,
    "D1": 11,
}
TWIN = BASE | {"src0": -5, "src1": -1}
CONTROLS = {"answer_changing_fixture": (TWIN, "ACD")}


def bands(s: dict[str, int]) -> list[tuple[F, F]]:
    length = s["rx"] - s["sx"]
    visible = []
    for near in (0, 2):
        for far in (0, 2):
            lower = [(F(0), F(s["src0"]))]
            upper = [(F(0), F(s["src1"]))]
            for n, i, x in (("n", near, s["nx"]), ("f", far, s["fx"])):
                a = F(s["sx"] - x, s["rx"] - x)
                lower.append((a, F(length * s[n + str(i)], s["rx"] - x)))
                upper.append((a, F(length * s[n + str(i + 1)], s["rx"] - x)))
            lo, hi = F(-1000), F(1000)
            for a, b in lower:
                for c, d in upper:
                    if c > a:
                        lo = max(lo, (d - b) / (a - c))
                    elif a > c:
                        hi = min(hi, (d - b) / (a - c))
                    elif b >= d:
                        hi = lo
            if lo < hi:
                visible.append((lo, hi))
    return sorted(visible)


def answer(s: dict[str, int]) -> str:
    visible = bands(s)
    assert all(a[1] < b[0] for a, b in zip(visible, visible[1:]))
    return "".join(
        c for c in "ABCD" if any(a < s[c + "0"] < s[c + "1"] < b for a, b in visible)
    )


def plates(s: dict[str, int]) -> list[Plate]:
    def mask(chart: OpticalSurvey, x: int, name: str) -> None:
        start = -8
        for k in range(4):
            y = s[name + str(k)]
            if k % 2 == 0:
                chart.rail((x, start), (x, y), STEEL, width=0.43, flush=True)
            else:
                start = y
            chart.witness(name + str(k), (x, y), y=name + str(k), color=IVORY)
        chart.rail((x, start), (x, 13), STEEL, width=0.43, flush=True)

    source = OpticalSurvey("INSTALLED STRIP EMITTER", (-2, 4, -8, 7), theme="clay")
    source.interval(
        "src",
        s["src0"],
        s["src1"],
        s["sx"],
        axis="y",
        color=LIGHT,
        label="EMITTING STRIP",
        flush=True,
    )
    source.witness("sx", (s["sx"], -7), x="sx", label="SOURCE STATION", color=BRASS)
    near = OpticalSurvey("NEAR MASK / TWO OPENINGS", (0, 9, -9, 14), theme="slate")
    mask(near, s["nx"], "n")
    near.witness("nx", (s["nx"], -8), x="nx", color=BRASS, label="NEAR MASK")
    far = OpticalSurvey(
        "FAR MASK AND REGISTERED RECEIVER", (5, 21, -9, 14), theme="clay"
    )
    mask(far, s["fx"], "f")
    far.witness("fx", (s["fx"], -8), x="fx", color=BRASS, label="FAR MASK")
    far.witness("rx", (s["rx"], -7), x="rx", color=BRASS, label="RECEIVER")
    receiver = OpticalSurvey(
        "RECEIVER STRIPS / SHARED TRANSVERSE ORIGIN", (0, 11, -8, 12), theme="slate"
    )
    for i, (c, color) in enumerate(zip("ABCD", COLORS, strict=True)):
        receiver.interval(
            c,
            s[c + "0"],
            s[c + "1"],
            2 + 2 * i,
            axis="y",
            color=color,
            label=c,
            flush=True,
        )
    return [
        source.plate,
        near.plate,
        far.plate,
        receiver.plate,
        spare_plate("SPARE MASK", "DETACHED / OTHER MOUNT", fixture="mask"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
