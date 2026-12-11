"""World geometry and registered source observations for dock receiver working-strip shade."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    STONE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("span", "Alo", "Ahi", "Blo", "Bhi", "Clo", "Chi", "Dlo", "Dhi", "Elo", "Ehi")
BASE_WORLD = dict(zip(FIELDS, (6, -8, -2, -4, 4, 7, 20, -12, -4, 4, 12), strict=True))
TWIN_WORLD = BASE_WORLD | {"span": 12}
CONTROLS = {"use_detached_calibration_ruler": (TWIN_WORLD, "D")}
SCALE = 0.37


def answer(state: dict[str, int]) -> str:
    def cover(k: str) -> int:
        return max(
            0,
            min(state["span"], state[k + "hi"]) - max(-state["span"], state[k + "lo"]),
        )

    lengths = {**{k: cover(k) for k in "ABC"}, "D": cover("D") + cover("E")}
    return "".join(k for k in "ABCD" if lengths[k] > state["span"])


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((1.5, 0.1), (21.0, 14.2), z=-0.32)
    rows = {k: (i - 1.5) * 2.55 for i, k in enumerate("ABCD")}
    rows["E"] = rows["D"]
    for y in sorted(set(rows.values())):
        s.box((1.42, y, 0.21), (13.0, 1.56, 0.42), STONE, "Dock receiver table")
    for k in "ABCD":
        y = rows[k]
        s.box(
            (0.0, y, 0.45),
            (2 * state["span"] * SCALE, 0.58, 0.06),
            PALETTE[0],
            "Marked receiving strip",
        )
        s.box((-5.66, y, 0.47), (0.85, 0.85, 0.08), PALETTE[6], "Fixture letter plate")
        s.label(k, (-5.66, y, 0.52), 0.59)
        for sign in (-1, 1):
            x = sign * state["span"] * SCALE
            s.box(
                (x, y - 0.28, 0.53),
                (0.088, 0.90, 0.085),
                PALETTE[1],
                "Working strip stop",
            )
    s.mark("span", (state["span"] * SCALE, -3.95, 0.59), PALETTE[1])
    s.box(
        (0, -5.11, 0.18), (2 * 12 * SCALE, 0.42, 0.32), TIMBER, "Detached survey ruler"
    )
    for k in range(-12, 13):
        x = k * SCALE
        s.box(
            (x, -5.11, 0.35),
            (0.036, 0.33 if k % 2 == 0 else 0.19, 0.020),
            INK,
            "Ruler tick",
        )
    s.mark("zero", (0.0, -5.11, 0.39), PALETTE[2])
    s.mark("ref", (12 * SCALE, -5.11, 0.39), PALETTE[3])
    # Bounded dark footprints are supplied by fitted overhead hoods. Their surveyed
    # center-plane edges are marked on the receiver, allowing a direct length read.
    for k in "ABCDE":
        y = rows[k]
        lo, hi = state[k + "lo"] * SCALE, state[k + "hi"] * SCALE
        s.box(
            ((lo + hi) / 2, y, 1.75), (hi - lo, 0.93, 0.19), BASE, "Opaque shadow hood"
        )
        for x in (lo, hi):
            s.box((x, y + 0.53, 1.08), (0.078, 0.11, 1.42), TIMBER, "Hood mount")
        # Visible registration pins stand at the plumb points of the vertical shadow edges.
        for suffix, x, hue in (("lo", lo, PALETTE[2]), ("hi", hi, PALETTE[3])):
            s.mark(k + suffix, (x, y - 0.49, 0.51), hue, 0.11)
    s.lighting = (0.16, 0)
    for x, y in ((6.5, 5.3), (-6.8, -5.7), (6.7, -4.8), (8.2, 5.0)):
        s.clutter((x, y, 0.05), size=(0.69, 0.50, 0.68))
    s.shot((-6.2, -11.7, 13.4), (-6.2, 0.1, 0.71), 12.4)
    s.shot(
        (2.18, -13.0, 21.5),
        (2.18, -0.60, 0.55),
        14.8,
        "span",
        "zero",
        "ref",
        *(k + e for k in "ABCDE" for e in ("lo", "hi")),
    )
    s.shot((0.0, -6.0, 5.0), (0.0, -5.1, 0.18), 10.0)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def decode(evidence: Record) -> dict[str, int]:
    shot = evidence["2"]
    zero, ref = (point(shot, name)[0] for name in ("zero", "ref"))
    recovered = {}
    for field in FIELDS:
        raw = 12 * (point(shot, field)[0] - zero) / (ref - zero)
        if abs(raw - round(raw)) >= 0.20:
            raise ValueError(f"Unresolved strip reading for {field}: {raw:.2f}")
        recovered[field] = round(raw)
    return recovered
