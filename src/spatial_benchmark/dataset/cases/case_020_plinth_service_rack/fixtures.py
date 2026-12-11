"""Guided rack and gauge bench assemblies."""

import bpy

from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import (
    ARROW_Y,
    BADGE_LOCATION,
    FACE_Y,
    GAUGE_THICK,
    GAUGE_X,
    GAUGE_Z,
    PEDESTAL_BADGE_Z,
    PIN_DEPTH,
    PLATE_Y,
    PLATE_Z,
    SHOE_BADGE_Z,
    SOCKET_DEPTH,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.model import (
    BADGES,
    CHOICES,
    LOCATOR_MARKS,
    LOWER_UNDERSIDE,
    PEDESTALS_X,
    PIN_RADIUS,
    PLATE_SIZE,
    SHOES_X,
    SOCKET_RADIUS,
    SOCKETS,
)
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.steel import (
    Materials,
    Obj,
    engrave_letter,
    face_box,
    flat_mesh,
    mask_shape,
    rod,
    slab,
)

TRAY = "Exhibit tray machined underside"
PADS = ("Upper screw pad", "Floor shoe pad")
CROSSBARS = "Transfer pedestal crossbar"
PAD_FACE_THICK = 0.051
TOP_CAP_WIDTH = 0.423
BOTTOM_CAP_WIDTH = 0.244
GAP_WALL = "Matte rack backing panel"
BEAM_TOP = 0.774
BADGE_MAT = "mark"


def detent_part(obj: Obj) -> None:
    # The stationary baffles separate the actual camera crops. Suppress more
    # distant indirect transport from these adjustable parts between the crops.
    obj.visible_diffuse = False
    obj.visible_glossy = False


def rack_frame(materials: Materials) -> None:
    for x in (-1.58, 1.58):
        cube(
            "Bolted steel guide post",
            (x, 0.119, 1.21),
            (0.112, 0.260, 2.42),
            materials["guide"],
        )
        cube(
            "Exhibit tray guide collar",
            (x, 0.012, 1.79),
            (0.19, 0.40, 0.164),
            materials["guide"],
        )
        cube("Anchor plate", (x, 0.070, 0.025), (0.235, 0.34, 0.05), materials["stem"])
        for y in (-0.03, 0.16):
            rod("Guide post floor bolt", (x, y), 0.022, 0.045, 0.067, materials["beam"])
    for z in (0.882, 1.443):
        cube(
            "Captive lateral rail",
            (0, 0.242, z),
            (3.074, 0.118, 0.075),
            materials["guide"],
        )
    cube(GAP_WALL, (0, 0.43, 1.23), (3.08, 0.065, 2.43), materials["wall"], bevel=0)
    cube(
        "Fixed upper carriage lighting baffle",
        (0, 0.068, 1.416),
        (3.220, 0.731, 0.036),
        materials["guide"],
        bevel=0,
    )
    cube(
        "Fixed rail shadow shield",
        (0, 0.315, 0.947),
        (3.05, 0.32, 0.091),
        materials["guide"],
    )
    face_box(TRAY, 0, FACE_Y, 1.78, (2.98, 0.418, 0.140), materials["tray"])
    cube("Lipped tray base", (0, -0.014, 1.88), (3.0, 0.40, 0.060), materials["guide"])
    for x in (-1.38, -0.84, 0.0, 0.74, 1.38):
        cube(
            "Tray underside fastener",
            (x, -0.207, 1.817),
            (0.025, 0.017, 0.025),
            materials["stem"],
        )


def pedestal(index: int, height: int, materials: Materials) -> None:
    x = PEDESTALS_X[index] / 1000
    z = height / 1000
    face_box(
        f"{CROSSBARS} {index}",
        x,
        FACE_Y,
        (BEAM_TOP + LOWER_UNDERSIDE / 1000) / 2,
        (1.061, 0.269, BEAM_TOP - LOWER_UNDERSIDE / 1000),
        materials["beam"],
    )
    cube(
        "Captured transfer pedestal",
        (x, 0.006, 1.092),
        (0.154, 0.38, 0.654),
        materials["guide"],
    )
    for plate_z in (0.882, 1.383):
        cube(
            "Guide carriage",
            (x, 0.143, plate_z),
            (0.254, 0.241, 0.114),
            materials["stem"],
        )
    face_box(
        "Upper screw fixing block",
        x,
        FACE_Y,
        1.458,
        (0.31, 0.25, 0.045),
        materials["beam"],
    )
    stem = rod(
        f"Upper adjuster {index}",
        (x, 0),
        0.045,
        1.459,
        z - PAD_FACE_THICK + 0.003,
        materials["stem"],
    )
    detent_part(stem)
    pad = face_box(
        f"{PADS[0]} {index}",
        x,
        FACE_Y,
        z - PAD_FACE_THICK / 2,
        (TOP_CAP_WIDTH, 0.240, PAD_FACE_THICK),
        materials["pad"],
    )
    detent_part(pad)
    badge = face_box(
        f"Pedestal badge {index}",
        x,
        -0.197,
        PEDESTAL_BADGE_Z,
        (0.126, 0.010, 0.084),
        materials["chart"],
    )
    badge.visible_diffuse = False
    for dx in (-0.019, 0.019) if index == 0 else (0,):
        face_box(
            f"Roman mark {index}",
            x + dx,
            -0.200,
            PEDESTAL_BADGE_Z,
            (0.013, 0.004, 0.055),
            materials[BADGE_MAT],
        )


def shoe(index: int, height: int, materials: Materials) -> None:
    x = SHOES_X[index] / 1000
    z = height / 1000
    slab(
        "Floor shoe anchor",
        (x, -0.061),
        (0.350, 0.343),
        0.009,
        0.092,
        materials["shoe"],
        0.008,
    )
    slab(
        "Continuous extension gusset",
        (x, -0.472),
        (0.202, 0.552),
        0.028,
        0.100,
        materials["shoe"],
        0.004,
    )
    cube(
        "Fixed shoe pedestal",
        (x, -0.082, 0.223),
        (0.210, 0.237, 0.312),
        materials["beam"],
    )
    cube(
        "Adjuster sleeve",
        (x, -0.082, 0.396),
        (0.115, 0.167, 0.057),
        materials["stem"],
        bevel=0.006,
    )
    stem = rod(
        f"Lower adjuster {index}",
        (x, -0.030),
        0.036,
        0.413,
        z - 0.040,
        materials["stem"],
    )
    detent_part(stem)
    pad = face_box(
        f"{PADS[1]} {index}",
        x,
        FACE_Y,
        z - 0.042 / 2,
        (BOTTOM_CAP_WIDTH, 0.209, 0.042),
        materials["pad"],
    )
    detent_part(pad)
    face_box(
        f"Shoe badge backing {index}",
        x,
        -0.210,
        SHOE_BADGE_Z,
        (0.121, 0.013, 0.080),
        materials["chart"],
    )
    mask_shape(
        f"Shoe badge {index}",
        BADGES[index],
        (x, -0.211, SHOE_BADGE_Z),
        0.027,
        materials[BADGE_MAT],
        front=True,
    )


def chart(name: str, x: float, y: float, z: float, materials: Materials) -> None:
    for i, (u, v) in enumerate(LOCATOR_MARKS):
        xy = (x + u / 1000, y + v / 1000)
        slab(
            f"{name} locator backing {i}",
            xy,
            (0.049, 0.049),
            z,
            z + 0.001,
            materials["chart"],
        )
        slab(
            f"{name} locator {i}",
            xy,
            (0.033, 0.033),
            z + 0.001,
            z + 0.0017,
            materials[BADGE_MAT],
        )
    arrow = (
        (-0.012, -0.030),
        (0.012, -0.030),
        (0.012, 0),
        (0.026, 0),
        (0, 0.028),
        (-0.026, 0),
        (-0.012, 0),
    )
    flat_mesh(
        f"{name} alignment arrow",
        (x, y + ARROW_Y, z + 0.001),
        arrow,
        materials["chart"],
    )


def bore_out(part: Obj, cutter: Obj) -> None:
    bpy.context.view_layer.objects.active = part
    hole = part.modifiers.new("Open machined sleeve", "BOOLEAN")
    hole.operation = "DIFFERENCE"
    hole.solver = "EXACT"
    hole.object = cutter
    bpy.ops.object.modifier_apply(modifier=hole.name)
    bpy.data.objects.remove(cutter, do_unlink=True)


def plates(world: Record, materials: Materials) -> None:
    dims = tuple(val / 1000 for val in PLATE_SIZE)
    for i, (x_mm, pattern) in enumerate(zip(SHOES_X, world["shoes"], strict=True)):
        x = x_mm / 1000
        tag = f"Inspection plate {i}"
        slab(
            f"Bore floor {i}",
            (x, PLATE_Y),
            dims,
            0.066,
            PLATE_Z - SOCKET_DEPTH,
            materials["bore"],
        )
        part = slab(
            tag, (x, PLATE_Y), dims, PLATE_Z - SOCKET_DEPTH, PLATE_Z, materials["plate"]
        )
        bpy.context.view_layer.objects.active = part
        bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
        for j, (u, v) in enumerate(SOCKETS[pattern]):
            opening = rod(
                f"Socket cutter {i}/{j}",
                (x + u / 1000, PLATE_Y + v / 1000),
                SOCKET_RADIUS / 1000,
                PLATE_Z - SOCKET_DEPTH - 0.01,
                PLATE_Z + 0.02,
                materials["bore"],
            )
            bore_out(part, opening)
        chart(tag, x, PLATE_Y, PLATE_Z, materials)
        u, v = BADGE_LOCATION
        slab(
            f"Inspection badge backing {i}",
            (x + u, PLATE_Y + v),
            (0.084, 0.058),
            PLATE_Z,
            PLATE_Z + 0.001,
            materials["chart"],
        )
        mask_shape(
            f"Inspection badge {i}",
            BADGES[i],
            (x + u, PLATE_Y + v, PLATE_Z + 0.002),
            0.026,
            materials[BADGE_MAT],
        )


def gauges(world: Record, materials: Materials) -> None:
    cube(
        "Gauge bench", (GAUGE_X, -0.713, 0.877), (3.48, 1.13, 0.097), materials["bench"]
    )
    cube(
        "Bench protective liner",
        (GAUGE_X, -0.713, 0.931),
        (3.43, 1.09, 0.012),
        materials["rubber"],
        bevel=0.004,
    )
    for x in (-1.49, 1.49):
        for y in (-1.08, -0.31):
            cube(
                "Bench leg",
                (GAUGE_X + x, y, 0.44),
                (0.102, 0.102, 0.85),
                materials["guide"],
            )
    dims = tuple(val / 1000 for val in PLATE_SIZE)
    for i, (x_mm, pattern) in enumerate(zip(SHOES_X, world["gauges"], strict=True)):
        x = GAUGE_X + x_mm / 1000
        letter = CHOICES[i]
        tag = f"Gauge {letter}"
        for offset in (-0.218, 0.218):
            slab(
                "Bench fixture rest block",
                (x + offset, PLATE_Y),
                (0.055, 0.297),
                0.936,
                GAUGE_Z - GAUGE_THICK,
                materials["shoe"],
                0.004,
            )
        slab(
            tag,
            (x, PLATE_Y),
            dims,
            GAUGE_Z - GAUGE_THICK,
            GAUGE_Z,
            materials["gauge"],
            0.004,
        )
        for j, (u, v) in enumerate(SOCKETS[pattern]):
            rod(
                f"Gauge pin {i}/{j}",
                (x + u / 1000, PLATE_Y + v / 1000),
                PIN_RADIUS / 1000,
                GAUGE_Z - GAUGE_THICK - PIN_DEPTH,
                GAUGE_Z + 0.0013,
                materials["pin"],
            )
        chart(tag, x, PLATE_Y, GAUGE_Z, materials)
        engrave_letter(
            letter,
            (x + BADGE_LOCATION[0], PLATE_Y + BADGE_LOCATION[1], GAUGE_Z + 0.0015),
            materials["chart"],
        )
