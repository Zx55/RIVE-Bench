"""Workshop architecture and evidence-neutral conservation equipment."""

from random import Random

from spatial_benchmark.blender.objects import cube
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.layout import GAUGE_X
from spatial_benchmark.dataset.cases.case_020_plinth_service_rack.steel import (
    Materials,
    rod,
)


def walls(materials: Materials) -> None:
    cube(
        "Cast workshop floor",
        (2.49, -1.66, -0.078),
        (9.51, 6.02, 0.152),
        materials["floor"],
        bevel=0,
    )
    cube(
        "Workshop plaster wall",
        (2.67, 0.68, 1.67),
        (10, 0.13, 3.39),
        materials["wall"],
        bevel=0,
    )
    cube(
        "Room skirting board",
        (2.68, 0.604, 0.068),
        (9.99, 0.040, 0.126),
        materials["slate"],
    )
    for x in (-1.94, 2.56):
        cube(
            "Facilities conduit",
            (x, 0.565, 1.82),
            (0.033, 0.059, 1.29),
            materials["stem"],
        )
    for i, y in enumerate((-2.39, -1.61, -0.83, -0.051)):
        cube(
            f"Concrete floor control joint {i}",
            (2.49, y, -0.001),
            (9.49, 0.003, 0.002),
            materials["slate"],
            bevel=0,
        )


def clutter(materials: Materials) -> None:
    rng = Random(2408)
    for x in (-1.91, 1.95):
        cube(
            "Rolling conservation cart steel deck",
            (x, 0.021, 1.05),
            (0.59, 0.64, 0.079),
            materials["slate"],
        )
        cube(
            "Cart bottom shelf",
            (x, 0.01, 0.25),
            (0.59, 0.64, 0.058),
            materials["slate"],
        )
        for dx in (-0.248, 0.248):
            for y in (-0.256, 0.281):
                cube(
                    "Square trolley tube",
                    (x + dx, y, 0.579),
                    (0.041, 0.043, 0.98),
                    materials["guide"],
                )
                rod(
                    "Caster tread",
                    (x + dx, y),
                    0.063,
                    0.022,
                    0.072,
                    materials["rubber"],
                )
        for i in range(3):
            dx = rng.uniform(-0.19, 0.19)
            cube(
                "Stacked conservation folders",
                (x + dx, 0.073, 1.115 + i * 0.044),
                (0.24, 0.34, 0.036),
                materials["paper"],
            )
        cube("Workshop bin", (x, 0.017, 0.411), (0.42, 0.44, 0.23), materials["guide"])
        cube(
            "Workshop bin rim",
            (x, 0.017, 0.532),
            (0.46, 0.48, 0.033),
            materials["stem"],
        )
        cube(
            "Unprinted parts-bag lid",
            (x, 0.017, 0.557),
            (0.36, 0.38, 0.018),
            materials["linen"],
        )

    for x, y, h in ((-1.47, 0.12, 0.32), (1.47, 0.16, 0.42)):
        cube(
            "Foam-lined stackable crate",
            (x, y, 1.91 + h / 2),
            (0.24, 0.26, h),
            materials["wood"],
        )
        for dz in (0.047, h - 0.033):
            cube(
                "Foam-lined crate stiffener",
                (x, y - 0.145, 1.91 + dz),
                (0.26, 0.037, 0.043),
                materials["wood"],
            )

    for dx in (-1.55, 1.55):
        for i in range(3):
            cube(
                "Stack of shop rags",
                (GAUGE_X + dx, -0.54 + rng.uniform(-0.045, 0.045), 0.947 + i * 0.023),
                (0.15, 0.29, 0.025),
                materials["linen"],
                bevel=0.009,
            )
        for i in range(2):
            rod(
                "Detached plain tool ferrule",
                (GAUGE_X + dx, -0.98 + i * 0.038),
                0.018,
                0.938,
                0.971,
                materials["stem"],
            )
    cube(
        "Cut off edge of supply tray",
        (GAUGE_X - 0.72, -0.229, 0.957),
        (0.40, 0.14, 0.044),
        materials["wood"],
        bevel=0.006,
    )
    for i in range(4):
        cube(
            "Thin folded layers in supply tray",
            (GAUGE_X - 0.71, -0.229, 0.985 + i * 0.014),
            (0.325, 0.118, 0.012),
            materials["paper"],
            bevel=0.002,
        )
