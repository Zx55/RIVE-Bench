"""Four keyed sockets share the front and rear insertion frames."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("px", "pz", *(f"{a}{k}" for a in "ABCD" for k in ("f", "r", "z")))
BASE_WORLD = dict(
    zip(FIELDS, (45, 105, 0, -1, 0, 1, 0, 0, 0, 0, 0, 0, 0, 1), strict=True)
)
TWIN_WORLD = {**BASE_WORLD, "Ar": 0, "Br": 1, "Cr": 1, "Dr": 1}
CONTROLS = {
    "rear_panel_shift": (TWIN_WORLD, "A"),
    "lower_rear_pair": ({**BASE_WORLD, "Dz": 0}, "CD"),
    "recentered_front": ({**BASE_WORLD, "Bf": 0}, "BC"),
}


def answer(w: dict[str, int]) -> str:
    return "".join(
        a
        for a in "ABCD"
        if w["px"] == 45 and w["pz"] == 105 and not any(w[f"{a}{k}"] for k in "frz")
    )


def panel(
    s: Space, x: float, y: float, z: float, phase: float, shade: tuple[int, int, int]
) -> None:
    left, right = x - 1.24, x + 1.24
    pins = (x - 0.45 + phase, x + 0.45 + phase)
    aperture = 0.15
    for lo, hi in (
        (left, pins[0] - aperture),
        (pins[0] + aperture, pins[1] - aperture),
        (pins[1] + aperture, right),
    ):
        s.box(
            ((lo + hi) / 2, y, z), (hi - lo, 0.22, 0.30), shade, "Slotted panel bridge"
        )
    for z0, z1 in ((0.09, z - aperture), (z + aperture, 2.24)):
        s.box(
            (x, y, (z0 + z1) / 2),
            (2.48, 0.22, z1 - z0),
            shade,
            "Solid cabinet panel below pin slots",
        )


def draw(w: dict[str, int]) -> Space:
    s = Space(lighting=(0.77, 290.0))
    s.floor((0.0, 1.5), (17.1, 12.2), 0.0, (159, 169, 149))
    s.floor((0.0, -3.1), (4.35, 2.82), 0.65, TIMBER)
    s.box((0.0, -3.1, 0.94), (1.41, 1.1, 0.54), BASE, "Tester casing")
    s.box((-0.42, -3.64, 0.91), (0.23, 0.17, 0.29), PALETTE[1], "Upright key offset")
    for side in (-1, 1):
        x = w["px"] / 100 * side
        z = w["pz"] / 100
        s.beam((x, -3.55, z), (x, -4.46, z), 0.114, PALETTE[1], "Fixed tester pin")
        s.mark(f"tester{side}", (x, -4.48, z), PALETTE[1], 0.083, face="front")
    s.mark("tester_datum", (0.0, -4.51, 0.74), PALETTE[5], 0.093, face="front")
    for i, a in enumerate("ABCD"):
        x = 3.6 * (i - 1.5)
        s.lamp((x + 0.67, 0.28, 1.54), (x, 0.64, 1.04), 14.0, 0.52)
        s.lamp((x + 0.76, 0.83, 1.43), (x, 1.10, 1.10), 14.0, 0.38)
        s.lamp((x + 0.71, 1.26, 1.51), (x, 1.36, 1.14), 11.0, 0.32)
        phase0 = 0.52 * w[f"{a}f"]
        phase1 = 0.52 * w[f"{a}r"]
        z1 = 1.04 + 0.58 * w[f"{a}z"]
        for y in (0.65, 1.10, 1.48):
            s.box(
                (x - 1.32, y, 1.18),
                (0.18, 0.23, 2.36),
                BASE,
                "Fixed sided cabinet upright",
            )
            s.box(
                (x + 1.32, y, 1.18),
                (0.18, 0.23, 2.36),
                BASE,
                "Opposite cabinet upright",
            )
        panel(s, x, 0.65, 1.04, phase0, (149, 159, 119))
        panel(s, x, 1.10, z1, phase1, (127, 157, 151))
        s.box((x, 1.50, 1.15), (2.58, 0.20, 2.3), TIMBER, "Rear contact plate")
        for side in (-1, 1):
            for g, y, z, offset in (("f", 0.65, 1.04, phase0), ("r", 1.10, z1, phase1)):
                xx = x + 0.45 * side + offset
                s.mark(
                    f"{a}{g}{side}",
                    (xx, y - 0.136, z - 0.151),
                    PALETTE[i],
                    0.089,
                    face="front",
                )
            xx = x + 0.45 * side + phase1
            s.box(
                (xx, 1.36, z1), (0.23, 0.09, 0.24), PALETTE[1], "Aligned electrical pad"
            )
        for g, y, z in (("f", 0.65, 0.52), ("r", 1.10, 0.52)):
            s.box((x, y - 0.14, z), (0.34, 0.052, 0.25), BASE, "Centering key seat")
            s.mark(f"{a}{g}key", (x, y - 0.179, z), PALETTE[5], 0.09, face="front")
            s.label(a, (x, y - 0.187, 1.96), 0.28, face="front")
        s.clutter((x + 1.53, 5.65, 0.37), size=(0.42, 0.59, 0.71))
    s.floor((4.95, -3.8), (4.26, 2.11), 0.13, TIMBER)
    s.box((4.85, -3.8, 0.59), (2.43, 0.24, 0.91), BASE, "Reversed spare plate")
    s.box((5.58, -3.96, 0.42), (0.24, 0.085, 0.22), PALETTE[1], "Spare opposite key")
    s.shot(
        (0.0, -5.10, 1.02),
        (0.0, -3.1, 1.02),
        4.9,
        "tester-1",
        "tester1",
        "tester_datum",
    )
    for code, y in (("f", -0.9), ("r", 0.80)):
        s.shot(
            (0.0, y, 1.19),
            (0.0, y + 1.0, 1.19),
            16.4,
            *(f"{a}{code}{side}" for a in "ABCD" for side in (-1, 1, "key")),
            height_pixels=235,
        )
    s.shot((4.90, -5.1, 4.5), (4.90, -3.8, 0.42), 5.1)
    return s


def decode(e: Record) -> dict[str, int]:
    left, right = (point(e["1"], f"tester{k}") for k in (-1, 1))
    result = {
        "px": round((right[0] - left[0]) * 4.90 * 50 / 1120),
        "pz": 5
        * round(
            (
                74
                + (point(e["1"], "tester_datum")[1] - (left[1] + right[1]) / 2)
                * 4.90
                * 100
                / 1120
            )
            / 5
        ),
    }
    for a in "ABCD":
        for i, code in enumerate("fr", 2):
            shot = e[str(i)]
            p, q = (point(shot, f"{a}{code}{side}") for side in (-1, 1))
            ox, oy = point(shot, f"{a}{code}key")
            result[f"{a}{code}"] = round(((p[0] + q[0]) / 2 - ox) * 16.4 / 1120 / 0.52)
            if code == "r":
                result[f"{a}z"] = round(
                    ((oy - (p[1] + q[1]) / 2) * 16.4 / 1120 - 0.369) / 0.58
                )
    return result


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)
