"""The actual selector, reservoir level witness, and spare stop-boards."""

from math import pi

from spatial_benchmark.dataset.authoring.spec import Record

from .forms import Mats, box, cylinder, pipe, plate, text
from .geometry import World
from .yard import LOWER_DATUM, ground


def feeder(world: World, m: Mats, dressed: bool) -> Record:
    ground(m, (-10.8, -0.6, -0.9, 8.2))
    box(
        "Feeder selector steel backing bed",
        (-9.45, 0.96, 0.046),
        (-2.63, 5.42, 0.22),
        m["source"],
        0.16,
    )
    for x, c, j in [(-7.61, "J", "J"), (-4.51, "B", "BLUE BAY")]:
        box(
            "Underfloor intake collar square concrete support",
            (x - 0.82, 0.36, 0.035),
            (x + 0.82, 1.68, 0.28),
            m[c],
            0.055,
        )
        if c == "J":
            plate(j, (x - 0.55, 0.64, 0.292), m, tint=c, size=0.34)
        else:
            plate(j, (x - 0.23, 0.60, 0.292), m, tint=c, size=0.3)
        pipe(
            "Fixed directional downstream intake run",
            [(x, 3.04, 0.603), (x, 2.91, 0.603), (x, 1.31, 0.603)],
            0.142,
            0.027,
            m["metal"],
        )
        cylinder("Open receiver round collar", (x, 1.30, 0.600), 0.226, 0.155, m[c])
        cylinder("Recessed intake throat", (x, 1.30, 0.679), 0.119, 0.014, m["black"])
        cylinder(
            "Standard facing upstream coupling",
            (x, 3.03, 0.600),
            0.193,
            0.191,
            m["metal"],
            (pi / 2, 0, 0),
        )
    x = -7.61 if world.feed == "J" else -4.51
    other = -4.51 if world.feed == "J" else -7.61
    y = 3.93
    supply = -6.06
    pipe(
        "Round continuous upstream feed head pipe",
        [(supply, 5.08, 0.61), (supply, 4.91, 0.61), (supply, 4.02, 0.61)],
        0.16,
        0.029,
        m["brass"],
    )
    k = 1 if x > supply else -1
    pipe(
        "Open round mutually exclusive selector elbow",
        [
            (supply, 4.05, 0.61),
            (supply, 3.98, 0.61),
            (supply + 0.07 * k, 3.91, 0.61),
            (x - 0.15 * k, 3.91, 0.61),
            (x - 0.06 * k, 3.85, 0.61),
            (x, 3.74, 0.61),
            (x, 3.53, 0.61),
            (x, 3.09, 0.61),
        ],
        0.16,
        0.029,
        m["brass"],
    )
    cylinder(
        "Sealed spare intake cap",
        (other, 3.153, 0.60),
        0.208,
        0.054,
        m["brass"],
        (pi / 2, 0, 0),
    )
    box(
        "Visible thick blanking bar over the spare intake",
        (other - 0.198, 3.115, 0.60),
        (other + 0.198, 3.24, 0.739),
        m["brass"],
        0.014,
    )
    for dx in (-0.118, 0.118):
        cylinder(
            "Visible fastener on the spare feed cap",
            (other + dx, 3.147, 0.73),
            0.037,
            0.034,
            m["cream"],
        )
    plate("FEED", (supply, 5.37, 0.322), m, size=0.33)
    for x0 in (-9.03, -3.10):
        for y0 in (1.19, 5.18):
            cylinder("Mounted plate screws", (x0, y0, 0.25), 0.063, 0.06, m["brass"])
    if dressed:
        box(
            "One idle hose guide behind enclosure",
            (-9.22, 5.95, -0.057),
            (-8.14, 6.18, 0.12),
            m["wood"],
            0.043,
        )
    return {
        "feed": world.feed,
        "plugged": "B" if world.feed == "J" else "J",
        "test_paths": [[-7.1, y, 0.755], [-5.0, y, 0.755]],
        "physical_couplings": [[-7.61, 3.15, 0.75], [-4.51, 3.15, 0.75]],
        "selector_ends": [[supply, 4.05, 0.61], [x, 3.09, 0.61]],
        "terminating_intake_width_m": 0.23,
    }


def reservoir(world: World, m: Mats, dressed: bool) -> Record:
    ground(m, (-16.3, -2.6, -7.1, 4.7))
    box(
        "Stone wall behind fixed head reservoir",
        (-15.1, 2.7, -0.02),
        (-8.8, 3.12, 2.48),
        m["stone"],
        0.022,
    )
    box(
        "Sealed teal rectangular head tank wall",
        (-14.00, 1.66, -0.153),
        (-10.02, 1.92, 1.51),
        m["reservoir"],
        0.11,
    )
    box(
        "Gauge-visible head tank interior",
        (-13.66, 1.49, -0.005),
        (-10.35, 1.66, 1.337),
        m["source"],
        0.052,
    )
    h = LOWER_DATUM + world.head / 100
    box(
        "Actual dyed test water volume",
        (-13.63, 1.425, 0.001),
        (-10.39, 1.61, h),
        m["liquid"],
        0.002,
    )
    box(
        "Pale horizontal liquid surface witness",
        (-13.63, 1.417, h - 0.014),
        (-10.39, 1.428, h + 0.009),
        m["liquid_edge"],
        0.002,
    )
    for x in (-13.72, -10.30):
        box(
            "Rounded brushed steel glazing clamp",
            (x - 0.048, 1.42, -0.04),
            (x + 0.048, 1.615, 1.415),
            m["metal"],
            0.025,
        )
    box(
        "Glass enclosure upper rail",
        (-13.79, 1.42, 1.337),
        (-10.22, 1.68, 1.477),
        m["metal"],
        0.029,
    )
    box(
        "Cast frame plinth",
        (-14.22, 1.42, -0.183),
        (-9.79, 2.0, -0.006),
        m["brass"],
        0.019,
    )
    box(
        "Dark mounting channel for outside scale",
        (-12.15, 1.381, 0.005),
        (-11.88, 1.442, 1.31),
        m["black"],
        0.014,
    )
    marks = []
    for cm in range(0, 121, 10):
        z = LOWER_DATUM + cm / 100
        wid = 0.23 if cm % 20 == 0 else 0.122
        box(
            "Actual rust datum or pale embossed ruler tick",
            (-12.05 - wid / 2, 1.367, z - 0.009),
            (-12.05 + wid / 2, 1.381, z + 0.009),
            m["datum" if cm == 0 else "cream"],
            0.001,
        )
        if cm % 20 == 0:
            text(
                "Actual engraving next to gauge",
                str(cm),
                (-11.69, 1.362, z),
                0.152,
                m["cream"],
                vertical=True,
            )
        if cm % 40 == 0:
            marks.append([-12.05, 1.365, z])
    box(
        "Actual base line shared with the sill gauges",
        (-13.61, 1.414, LOWER_DATUM - 0.007),
        (-12.17, 1.428, LOWER_DATUM + 0.007),
        m["datum"],
        0.001,
    )
    if dressed:
        box(
            "Idle timber wrench shelf beyond gauge",
            (-14.91, 1.69, 0.24),
            (-14.33, 2.16, 0.35),
            m["wood"],
            0.032,
        )
    return {
        "head_actual_cm": world.head,
        "ruler": marks,
        "liquid": [-13.02, 1.413, h],
        "water_sample_line": [[-13.4, 1.413, h], [-12.55, 1.413, h]],
        "surface_is_single_level": True,
        "gauge_datum_cm": 0,
    }


def storage(m: Mats, dressed: bool) -> Record:
    ground(m, (-14.0, 7.12, -3.2, 13.24))
    box(
        "Four-board storage unit",
        (-12.65, 8.55, 0.020),
        (-5.35, 11.70, 0.28),
        m["source"],
        0.12,
    )
    for y in (8.88, 11.42):
        box(
            "Heavy rubberized rack rail",
            (-12.39, y - 0.071, 0.316),
            (-5.61, y + 0.071, 0.45),
            m["metal"],
            0.021,
        )
    for j, k in enumerate("ABCD"):
        x = -11.67 + j * 1.78
        box(
            "Actual square-closing wooden stop-board",
            (x - 0.61, 9.05, 0.325),
            (x + 0.61, 11.33, 0.51),
            m["wood"],
            0.028,
        )
        for a in (x - 0.536, x + 0.536):
            box(
                "Positive-width weather seal on stop-board",
                (a - 0.055, 9.08, 0.50),
                (a + 0.055, 11.27, 0.55),
                m["seal"],
                0.012,
            )
        for a in (9.51, 10.87):
            box(
                "Heavy band welded across stop-board",
                (x - 0.63, a - 0.10, 0.504),
                (x + 0.63, a + 0.10, 0.566),
                m["metal"],
                0.017,
            )
        plate(k, (x, 10.31, 0.582), m, size=0.38)
    return {
        "four_separate_boards": True,
        "positive_seal_width_m": 0.11,
        "each_stops_one_throat": True,
    }
