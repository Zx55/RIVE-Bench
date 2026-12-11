"""Dressed orthographic source surveys for the frozen spatial case."""

from spatial_benchmark.dataset.authoring.room_survey import (
    BRASS,
    IVORY,
    RUST,
    STEEL,
    TEAL,
    WOOD,
    Survey,
)
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Plate, layout
from spatial_benchmark.dataset.authoring.workshop_fixture.marking import COLORS

CASE_ID = "reflected_label_depth_rack"
QUERY = "room_reflected_label_depth_rack"
TITLE = "Reflected label at a hidden rack height"
QUESTION = "From which eye marks could you see the blue label directly through the opening? Both guide views show the same sightline aimed at its mirror image. The label is on the keyed rack. Choose all that apply."
OPTIONS = {c: f"Eye {c}" for c in "ABCD"}


NAMES = (
    "mirror",
    "sx",
    "sy",
    "sz",
    "hy",
    "hz",
    "rack",
    "y0",
    "y1",
    "z0",
    "z1",
    *(f"{c}{k}" for c in "ABCD" for k in "yz"),
)
BASE = dict(
    zip(
        NAMES,
        (10, 4, 0, 16, 12, 24, 6, 4, 24, 19, 26, -6, 13, 12, 28, 32, 16, 8, 18),
        strict=True,
    )
)
TWIN = BASE | {"rack": 8}
CONTROLS = {"farther_keyed_rack": (TWIN, "D")}


def answer(s: dict[str, int]) -> str:
    d = s["mirror"] - s["sx"]
    v = s["mirror"] - s["rack"]
    y = s["hy"] * d + (s["hy"] - s["sy"]) * v
    z = s["hz"] * d + (s["hz"] - s["sz"]) * v
    result = ""
    for c in "ABCD":
        yc = (s["rack"] - 3) * s[c + "y"] * d + 3 * y
        zc = (s["rack"] - 3) * s[c + "z"] * d + 3 * z
        r = s["rack"] * d
        if s["y0"] * r < yc < s["y1"] * r and s["z0"] * r < zc < s["z1"] * r:
            result += c
    return result


def guide(s: dict[str, int], elevation: bool) -> Plate:
    k = "z" if elevation else "y"
    obs = Survey(
        "Keyed sight guide in elevation" if elevation else "Keyed sight guide in plan",
        (1, 12, -1, 10),
        theme="clay" if elevation else "limestone",
    )
    obs.axis("x", 1, 12)
    obs.axis("y", -4, 40, values_per_tick=4)
    sx, m = s["sx"], s["mirror"]
    a, b = s["s" + k] / 4, s["h" + k] / 4
    obs.wall((m + 0.16, 0), (m + 0.16, 9), WOOD, thickness=0.32, height=0.56)
    obs.segment((m, 0), (m, 9), STEEL, width=0.12, height=0.87)
    obs.arrow((sx, a), (m, b), TEAL)
    obs.mark("scope", (sx, a), color=BRASS, label="KEYED EYE", z=0.61)
    obs.mark("strike", (m, b), color=IVORY, z=0.94)
    obs.read("s" + k, "scope", "y", s["s" + k], ticks=4)
    obs.read("h" + k, "strike", "y", s["h" + k], ticks=4)
    if not elevation:
        obs.read("sx", "scope", "x", sx)
        obs.read("mirror", "strike", "x", m)
    obs.text((6, 8.8), "HEIGHT / Z" if elevation else "LATERAL / Y")
    obs.text((7.8, 7.6), "SILVER TOWARD SCOPE")
    return obs.plate


def rack(s: dict[str, int]) -> Plate:
    x = s["rack"]
    obs = Survey("Selected rack depth survey", (1, 11, -2, 6), theme="slate")
    obs.axis("x", 1, 11)
    obs.wall((x, -0.4), (x, 3.3), WOOD, height=0.64)
    obs.mark("key", (x, 2), color=BRASS, label="ACTIVE RACK", z=0.98)
    obs.read("rack", "key", "x", x)
    obs.rect((x + 1.81, 4.01), (0.65, 0.45), RUST, height=0.26)
    obs.text((5.4, 5.1), "BLUE LABEL ON THE RACK FACE")
    return obs.plate


def opening(s: dict[str, int]) -> Plate:
    obs = Survey(
        "Registered eye elevations and actual opening at X=3",
        (-3, 11, 1, 9),
        theme="linen",
    )
    obs.axis("x", -12, 44, values_per_tick=4)
    obs.axis("y", 4, 36, values_per_tick=4)
    y0, y1, z0, z1 = (s[key] / 4 for key in ("y0", "y1", "z0", "z1"))
    for a, b in zip(
        ((y0, z0), (y1, z0), (y1, z1), (y0, z1)),
        ((y1, z0), (y1, z1), (y0, z1), (y0, z0)),
        strict=True,
    ):
        obs.wall(a, b, WOOD, thickness=0.17, height=0.58)
    for key, at, axis in (
        ("y0", (y0, (z0 + z1) / 2), "x"),
        ("y1", (y1, (z0 + z1) / 2), "x"),
        ("z0", ((y0 + y1) / 2, z0), "y"),
        ("z1", ((y0 + y1) / 2, z1), "y"),
    ):
        obs.mark(key, at, color=IVORY, z=0.91)
        obs.read(key, key, axis, s[key], ticks=4)
    for c, col in zip("ABCD", COLORS, strict=True):
        obs.mark(
            c,
            (s[c + "y"] / 4, s[c + "z"] / 4),
            color=col,
            label=c,
            z=0.62,
            label_offset=(0.24, -0.24),
        )
        obs.read(c + "y", c, "x", s[c + "y"], ticks=4)
        obs.read(c + "z", c, "y", s[c + "z"], ticks=4)
    obs.text((4.7, 8.36), "EYE MARKS AT X=0")
    obs.text((7.7, 7.2), "OPENING AT X=3")
    obs.text((2.9, 1.7), "HORIZONTAL = Y; VERTICAL = Z")
    return obs.plate


def geometry() -> Record:
    w = {"base": BASE, "twin": TWIN}
    return layout(
        NAMES,
        w,
        lambda v: [
            guide(w[v], False),
            guide(w[v], True),
            rack(w[v]),
            opening(w[v]),
            spare(),
        ],
        answer,
    )


def spare() -> Plate:
    obs = Survey(
        "Nearby spare fixture on the lower workbench", (-2, 9, -4, 4), theme="linen"
    )
    obs.wall((2, -2), (2, 1.4), WOOD, thickness=0.43, height=0.55)
    obs.segment((1.78, -2), (1.78, 1.4), STEEL, width=0.12, height=0.80)
    obs.mark("rust_tag", (4.15, 0.25), color=RUST, label="RUST TAG", z=0.76)
    obs.text((2, -3.15), "SPARE FIXTURE / OFFSET KEY")
    return obs.plate
