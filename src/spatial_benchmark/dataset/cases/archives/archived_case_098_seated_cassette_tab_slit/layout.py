"""Three calibrated exposures of the cassette and its actual receiver."""

from spatial_benchmark.dataset.authoring.optics_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    WOOD,
    OpticalSurvey,
    spare_plate,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout

CASE_ID = "seated_cassette_tab_slit"
TITLE = "Seated Cassette Tab Slit"
DISPLAY = "DBCA"
BASE = dict(tab_a=1, tab_b=2, tab_c=4, tab_d=7, slit_lo=0, slit_hi=3, end=8)
TWIN = BASE | {"end": 0}
CONTROLS = {"loose_identity": (TWIN, "BD")}


def answer(s: dict[str, int]) -> str:
    end = s["end"]
    mounted = [end + (1 if end == 0 else -1) * s[f"tab_{c}"] for c in "abcd"]
    valid = [
        key
        for key, x in zip(DISPLAY, mounted, strict=True)
        if s["slit_lo"] < x < s["slit_hi"]
    ]
    return "".join(sorted(valid))


def cassette(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("LOOSE CASSETTE / TAB RAIL", (-1, 9, 0, 6), theme="linen")
    p.rect((4, 2.9), (8.6, 2.2), STEEL, height=0.26)
    p.rect((4, 3.1), (8.05, 0.73), WOOD, height=0.23, foot=0.45)
    for cy in (2.75, 3.25):
        p.rect((0.25, cy), (0.60, 0.25), RUST, height=0.23, foot=0.60)
    for i, lab in zip("abcd", DISPLAY, strict=True):
        field = f"tab_{i}"
        x = s[field]
        p.rect((x, 3.1), (0.35, 0.84), BRASS, height=0.28, foot=0.62)
        p.witness(field, (x, 3), x=field, color=IVORY, z=1.18)
        p.text((x, 4.08), lab, size=0.34)
    p.text((0.35, 1.06), "Split cleat")
    return p.plate


def receiver(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("FIXED RECEIVER / OUTSIDE FACE", (-1, 9, 0, 6), theme="slate")
    lo, hi = s["slit_lo"], s["slit_hi"]
    p.rect((4, 2.85), (8.8, 2.1), STEEL, height=0.32)
    p.rect(((lo + hi) / 2, 3.15), (hi - lo, 0.57), (45, 48, 52), height=0.06, foot=0.57)
    p.rail((lo, 2.78), (hi, 2.78), BRASS, width=0.11)
    p.rail((lo, 3.50), (hi, 3.50), BRASS, width=0.11)
    p.witness("slit_lo", (lo, 3), x="slit_lo", z=1.18)
    p.witness("slit_hi", (hi, 3), x="slit_hi", z=1.18)
    frame_keys(p)
    return p.plate


def frame_keys(p: OpticalSurvey) -> None:
    """Identical unequal register bosses persist between receiver views."""
    p.rect((0, 1.41), (0.43, 0.54), BRASS, height=0.27)
    for dx in (-0.16, 0.16):
        p.plate.disk(p.xy(8 + dx, 1.41), 0.13, WOOD, z=0.57)


def cleat(s: dict[str, int]) -> Plate:
    p = OpticalSurvey("SEATED CASSETTE / REAR LATCH", (-1, 9, 0, 6), theme="limestone")
    p.rect((4, 3), (8.55, 1.68), STEEL, height=0.37)
    for x in (0, 8):
        p.rect((x, 3), (0.66, 1.8), (42, 54, 60), height=0.2, foot=0.53)
    end = s["end"]
    direction = 1 if end == 0 else -1
    for cy in (2.75, 3.25):
        p.rect((end + direction * 0.25, cy), (0.60, 0.25), RUST, height=0.23, foot=0.62)
    p.witness("end", (end, 3), x="end", z=1.18)
    p.text((end + direction * 0.93, 4.43), "Split cleat")
    frame_keys(p)
    return p.plate


def plates(s: dict[str, int]) -> list[Plate]:
    return [
        cassette(s),
        receiver(s),
        cleat(s),
        spare_plate("DUST CAP AT BENCH", "Detached transport cover", fixture="housing"),
    ]


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda v: plates(worlds[v]), answer)
