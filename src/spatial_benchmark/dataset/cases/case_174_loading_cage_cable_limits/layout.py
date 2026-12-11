"""Measured geometry and physical observations for Cable around the loading cage."""

from spatial_benchmark.dataset.authoring.room_survey import Survey
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.mechanical_register import foil

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    RUST,
    STEEL,
    TEAL,
    WOOD,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import PAINT

CASE_ID = "loading_cage_cable_limits"
PERMUTATION = "BACD"
FIXTURE_LABELS = dict(zip("ABCD", ("I", "II", "III", "IV"), strict=True))
OPTIONS = {
    option: f"Hook {FIXTURE_LABELS[key]}"
    for option, key in zip("ABCD", "BACD", strict=True)
}

State = dict[str, int]
BASE = dict(
    cap=12,
    lead=0,
    yA=-3,
    xA=6,
    tailA=2,
    xB=7,
    yC=3,
    xC=6,
    yD=2,
    xD=7,
    riseC=5,
    cageXlo=3,
    cageXhi=5,
    cageYlo=-1,
    cageYhi=1,
)
TWIN = BASE | {"lead": 2}
CONTROL_WORLDS = {
    "omit_view_1": TWIN,
    "omit_view_2": BASE | {"xC": 3},
    "omit_view_3": BASE | {"riseC": 1},
}


def solve(p: State) -> str:
    lengths = dict(
        A=-p["yA"] + p["xA"] + p["tailA"],
        B=p["xB"],
        C=p["yC"] + p["xC"] + p["riseC"],
        D=p["yD"] + p["xD"],
    )
    valid = []
    for c, d in lengths.items():
        y = 0 if c == "B" else p["y" + c]
        hit = (
            p["cageXlo"] <= p["x" + c]
            and 0 <= p["cageXhi"]
            and p["cageYlo"] <= y <= p["cageYhi"]
        )
        if d + p["lead"] <= p["cap"] and not hit:
            valid.append(c)
    return "".join(valid)


def feed(p: State) -> Plate:
    view = Survey(
        "Fitted reel leads into the primary junction",
        (-1.5, 13.5, -2.1, 3.05),
        theme="clay",
    )
    view.axis("x", -1, 13)
    view.rect((5.7, 0.1), (13.2, 1.07), WOOD, height=0.19)
    view.accent((p["lead"], 0.2), STEEL, radius=0.43)
    view.mark("lead", (p["lead"], 0.2), label="LIVE LEAD", color=BRASS, z=0.54)
    view.read("lead", "lead", "x", p["lead"])
    view.segment((0, 1.48), (p["cap"], 1.48), TEAL, width=0.19, height=0.4)
    view.mark(
        "cap", (p["cap"], 1.48), label="CABLE END", z=0.55, label_offset=(-0.43, 0.35)
    )
    view.read("cap", "cap", "x", p["cap"])
    view.text((4.9, 2.31), "ISSUED CABLE FROM 0")
    return view.plate


def plan(p: State) -> Plate:
    view = Survey(
        "Plan of the fitted hook guides", (-2.0, 8.6, -4.3, 4.7), theme="limestone"
    )
    view.axis("x", -1, 8)
    view.axis("y", -4, 4)
    for c, color in zip("ABCD", PAINT, strict=False):
        x = p["x" + c]
        y = p.get("y" + c, 0)
        view.segment(
            (0, 0), (0, y), color, width=0.09, height=0.30 + 0.05 * "ABCD".index(c)
        ) if y else None
        view.segment((0, y), (x, y), color, width=0.14, height=0.42)
        if c == "A":
            view.segment((x, y), (x, y + p["tailA"]), color, width=0.13, height=0.42)
            view.mark(
                "tailA",
                (x, y + p["tailA"]),
                label=FIXTURE_LABELS["A"],
                color=BRASS,
                z=0.53,
            )
            view.read("tailA", "tailA", "y", y + p["tailA"])
            view.plate.measurements["tailA"]["start"] -= y
        else:
            view.text((x + 0.32, y), FIXTURE_LABELS[c], z=0.55, size=0.44)
        view.mark("x" + c, (x, y), z=0.54)
        view.read("x" + c, "x" + c, "x", x)
        if c != "B":
            view.mark("y" + c, (1.24, y), z=0.54)
            view.read("y" + c, "y" + c, "y", y)
    view.mark("zero", (0, 0), color=BRASS, label="JUNCTION", z=0.68)
    return view.plate


def fence(p: State) -> Plate:
    view = Survey(
        "Installed cage curb and C-guide rise", (-2.0, 8.6, -2.6, 6.2), theme="slate"
    )
    view.axis("x", -1, 8)
    view.axis("y", -2, 6)
    x1, x2, y1, y2 = (p[k] for k in ("cageXlo", "cageXhi", "cageYlo", "cageYhi"))
    view.rect(((x1 + x2) / 2, (y1 + y2) / 2), (x2 - x1, y2 - y1), RUST, height=0.62)
    view.text(((x1 + x2) / 2, (y1 + y2) / 2), "SOLID CAGE", z=0.92, size=0.32)
    for name, x, y in (("lo", x1, y1), ("hi", x2, y2)):
        view.mark("cage" + name, (x, y), color=BRASS, z=0.91)
        view.read("cageX" + name, "cage" + name, "x", x)
        view.read("cageY" + name, "cage" + name, "y", y)
    r = p["riseC"]
    view.rect((6.9, r / 2), (0.58, r), STEEL, height=0.33)
    view.mark(
        "riseC", (6.9, r), label="TOP OF III RISER", label_offset=(-0.85, 0.32), z=0.68
    )
    view.read("riseC", "riseC", "y", r)
    view.text((6.8, -1.75), "RISER ELEVATION", size=0.24)
    return view.plate


def plates(p: State) -> list[Plate]:
    return [
        feed(p),
        plan(p),
        fence(p),
        foil(
            "Removed cable reel socket",
            identity="SPARE REEL / OUTLET NOT SEATED",
            shape="circle",
            span=6.8,
            offsets=(-1.7, 2.3),
            theme=1,
        ),
    ]


def answer(state: State) -> str:
    return "".join(sorted(PERMUTATION["ABCD".index(c)] for c in solve(state)))


CONTROLS = {name: (state, answer(state)) for name, state in CONTROL_WORLDS.items()}


def geometry() -> Record:
    worlds = {"base": BASE, "twin": TWIN}
    return layout(tuple(BASE), worlds, lambda variant: plates(worlds[variant]), answer)
