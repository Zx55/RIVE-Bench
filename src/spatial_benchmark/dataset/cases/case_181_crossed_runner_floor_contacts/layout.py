"""World geometry and registered source observations for crossed runners and tray foot contacts."""

from spatial_benchmark.dataset.authoring.service_scene import (
    BASE,
    INK,
    PALETTE,
    TIMBER,
    Space,
    make_layout,
    point,
)
from spatial_benchmark.dataset.authoring.spec import Record

FIELDS = ("planted_is_a", "gap", "prop_is_c")
BASE_WORLD = {"planted_is_a": 0, "gap": 3, "prop_is_c": 1}
TWIN_WORLD = BASE_WORLD | {"planted_is_a": 1}
CONTROLS = {
    "match_heel_sleeves_to_tray_colors": (TWIN_WORLD, "AD"),
    "assume_floor_contact": (BASE_WORLD | {"gap": 0}, "ABD"),
    "remove_wrong_pedestal": (BASE_WORLD | {"prop_is_c": 0}, "BC"),
}


def answer(state: dict[str, int]) -> str:
    return "".join(
        k
        for k, v in zip(
            "ABCD",
            (
                state["planted_is_a"] or not state["gap"],
                not state["planted_is_a"] or not state["gap"],
                not state["prop_is_c"],
                state["prop_is_c"],
            ),
            strict=True,
        )
        if v
    )


def draw(state: dict[str, int]) -> Space:
    s = Space()
    s.floor((0.0, 0.0), (18.2, 11.2))
    centers = (-5.9, -2.0, 2.3, 6.4)
    for k, (letter, x) in enumerate(zip("ABCD", centers, strict=True)):
        s.box((x, -1.3, 2.70), (2.9, 2.0, 0.30), TIMBER, "Tray top")
        for y in (-2.22, -0.38):
            s.box((x, y, 2.93), (2.89, 0.17, 0.40), PALETTE[k], "Tray lip")
        s.box((x, -2.20, 3.12), (0.69, 0.60, 0.09), PALETTE[6], "Tray letter plate")
        s.label(letter, (x, -2.20, 3.172), 0.53)
        s.box((x, -2.31, 3.36), (0.86, 0.06, 0.55), PALETTE[6], "Front letter plate")
        s.label(letter, (x + 0.10, -2.344, 3.35), 0.40, face="front")
        if letter in "CD":
            s.mark(
                f"{letter.lower()}tag",
                (x - 0.27, -2.345, 3.35),
                PALETTE[k],
                0.105,
                face="front",
            )
    grounded_x, suspended_x = -6.0, -2.0
    origins = centers[:2] if state["planted_is_a"] else centers[1::-1]
    for left_x, foot_x, sleeve, z, tag in (
        (origins[0], grounded_x, PALETTE[0], 2.24, "root"),
        (origins[1], suspended_x, PALETTE[1], 1.62, "hover"),
    ):
        s.beam(
            (left_x, -1.4, 2.56), (left_x, -1.4, z), 0.25, INK, "Tray threaded fastener"
        )
        s.beam(
            (left_x, -1.4, z), (left_x, 0.6, z), 0.33, INK, "Runner segment under tray"
        )
        s.beam(
            (left_x, 0.6, z),
            (foot_x, 2.0, z),
            0.33,
            INK,
            "Registered structural runner",
        )
        lower = 0.0 if tag == "root" else state["gap"] * 0.26
        s.box(
            (foot_x, 2.0, (z + lower) / 2), (0.43, 0.44, z - lower), INK, "Stand foot"
        )
        s.box(
            (foot_x, 2.0, lower + 0.20),
            (0.49, 0.49, 0.22),
            sleeve,
            "Replaceable heel sleeve",
        )
        s.box((foot_x, 2.0, z + 0.01), (0.47, 0.47, 0.22), sleeve, "Heel head collar")
        s.mark(f"{tag}head", (left_x, 0.53, z + 0.19), BASE, 0.126)
        s.mark(f"{tag}heel", (foot_x, 1.73, lower + 0.13), sleeve, 0.13, face="front")
    removable = 2 if state["prop_is_c"] else 3
    for k in (2, 3):
        x = centers[k]
        s.box(
            (x, -1.3, 1.275),
            (0.76, 0.78, 2.55),
            PALETTE[1] if k == removable else BASE,
            "Striped removable prop" if k == removable else "Grounded pedestal",
        )
        if k == removable:
            for p in range(5):
                s.box(
                    (x, -1.699, 0.29 + 0.43 * p),
                    (0.79, 0.028, 0.17),
                    PALETTE[6],
                    "Prop stripe",
                )
            s.mark("stripe", (x, -1.72, 1.15), PALETTE[6], 0.13, face="front")
    s.box((-4.02, -2.78, 2.20), (7.48, 0.12, 2.12), BASE, "Front stand valance")
    for x in (-7.64, -0.41):
        s.box((x, -2.78, 0.76), (0.10, 0.13, 1.52), BASE, "Independent fascia leg")
    for label, x in (("left", centers[0]), ("right", centers[1])):
        s.mark(label, (x, -0.02, 2.91), PALETTE[1], 0.125)
        s.box((x, -0.02, 2.72), (0.50, 0.38, 0.32), INK, "Back attachment plate")
    s.mark("level", (-1.38, 1.73, 0.13), PALETTE[6], 0.12, face="front")
    s.box((-1.38, 1.84, 0.15), (0.32, 0.18, 0.3), BASE, "Floor datum button")
    s.box((-7.4, 4.45, 0.78), (3.17, 1.3, 0.38), TIMBER, "Spare runners rack")
    s.beam(
        (-8.6, 4.40, 1.2),
        (-6.2, 4.50, 1.2),
        0.31,
        PALETTE[3],
        "Spare unmounted runner",
    )
    for x, y in ((-7.0, 3.1), (7.5, 2.2), (0.9, -4.3), (6.4, 4.4)):
        s.clutter((x, y, 0.34))
    s.shot((0.0, -15.5, 4.1), (0.0, -1.4, 1.5), 17.0, "ctag", "dtag", "stripe")
    s.shot(
        (-3.9, 0.11, 13.0),
        (-3.9, 0.2, 1.7),
        9.8,
        "roothead",
        "hoverhead",
        "left",
        "right",
    )
    s.shot(
        (-4.0, -7.7, 0.76),
        (-4.0, 2.0, 0.76),
        7.5,
        "rootheel",
        "hoverheel",
        "level",
    )
    s.shot((-6.7, 7.15, 4.6), (-7.5, 4.45, 0.86), 5.0)
    return s


def geometry() -> Record:
    return make_layout(FIELDS, {"base": BASE_WORLD, "twin": TWIN_WORLD}, draw, answer)


def _read_geometry(evidence: Record) -> tuple[float, float, float, float]:
    front, back, side = (evidence[str(i)] for i in range(1, 4))
    stripe, c, d = (point(front, key)[0] for key in ("stripe", "ctag", "dtag"))
    head, left, right = (point(back, key)[0] for key in ("roothead", "left", "right"))
    planted, foot, floor = (
        point(side, key)[1] for key in ("rootheel", "hoverheel", "level")
    )
    return (
        abs(stripe - d) - abs(stripe - c),
        abs(head - right) - abs(head - left),
        abs(planted - floor),
        abs(foot - floor),
    )


def audit(evidence: Record) -> Record:
    prop_margin, runner_margin, planted_gap, gap = _read_geometry(evidence)
    # Each distance uses two centers, each allowed to move by three raster pixels.
    return {
        "center_uncertainty_px": 3,
        "prop_signed_registration_margin_px": [prop_margin - 12, prop_margin + 12],
        "runner_signed_registration_margin_px": [
            runner_margin - 12,
            runner_margin + 12,
        ],
        "planted_heel_offset_px": [max(0, planted_gap - 6), planted_gap + 6],
        "other_heel_offset_px": [max(0, gap - 6), gap + 6],
    }


def decode(evidence: Record) -> dict[str, int]:
    prop_margin, runner_margin, planted_gap, gap = _read_geometry(evidence)
    if abs(prop_margin) - 12 < 100 or abs(runner_margin) - 12 < 100:
        raise ValueError(
            f"Unresolved prop or runner identity: {(prop_margin, runner_margin)}"
        )
    if planted_gap + 6 >= 20 or not (gap + 6 < 20 or gap - 6 > 70):
        raise ValueError(f"Unresolved floor gap: {(planted_gap, gap)}")

    return {
        "planted_is_a": int(runner_margin > 0),
        "gap": 3 if gap > 70 else 0,
        "prop_is_c": int(prop_margin > 0),
    }
