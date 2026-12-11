"""Stable park context outside the spillway evidence plane."""

from math import cos, sin
from random import Random

import bpy

from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.layout import (
    TILE,
    meters,
)
from spatial_benchmark.dataset.cases.case_026_rain_garden_spillway.mesh import box

Material = bpy.types.Material


def grounds(palette: dict[str, Material], dressed: bool) -> None:
    box("Graded earth", (4, 3, -1.65), (20, 18, 0.3), palette["soil"])
    box("Park circulation path", (4, -2.3, -0.48), (14, 4.6, 0.32), palette["path"])
    box(
        "Service path along receiving turf",
        (-2.1, 3.4, -0.62),
        (4.2, 8, 0.31),
        palette["path"],
    )
    box(
        "East park retaining strip",
        (8.45, 2.9, -0.43),
        (0.402, 5.9, 0.51),
        palette["path"],
    )
    for x in range(-3, 12):
        box(
            "Walkway ashlar seam",
            (x, -2.28, -0.315),
            (0.017, 4.48, 0.009),
            palette["grout"],
        )

    box("Irrigated south lawn", (4, -5.2, -0.51), (13.2, 3.5, 0.27), palette["leaves0"])
    box(
        "Blue curb rain planting", (4, 8.64, -0.79), (8.34, 3.08, 0.19), palette["soil"]
    )
    box(
        "Orange end rain planting", (9.66, 3, -0.8), (2.4, 8.15, 0.18), palette["mulch"]
    )
    box(
        "West park planting", (-0.50, 6.91, -0.45), (0.88, 2.38, 0.22), palette["mulch"]
    )

    for x in (-1.38, 9.49):
        bench(x, -1.9, palette)
    bench(9.46, 5.65, palette)
    shrubs(palette, dressed)
    backdrop(palette, dressed)


def bench(x: float, y: float, palette: dict[str, Material]) -> None:
    for dx in (-0.71, 0.71):
        box("Park bench leg", (x + dx, y, 0.01), (0.11, 0.48, 0.67), palette["iron"])
    for dy in (-0.27, -0.10, 0.07, 0.24):
        box(
            "Oiled wood seat slat",
            (x, y + dy, 0.35),
            (1.72, 0.142, 0.072),
            palette["wood"],
        )
    for z in (0.62, 0.8):
        box(
            "Oiled wood back slat",
            (x, y + 0.28, z),
            (1.72, 0.078, 0.144),
            palette["wood"],
        )


def shrubs(palette: dict[str, Material], dressed: bool) -> None:
    rng = Random(8518)
    beds = [
        (8.91, 1.09),
        (8.91, 4.24),
        (-0.52, 6.13),
        (0.32, 7.64),
        (2.08, 7.62),
        (3.9, 7.63),
        (5.91, 7.62),
        (7.69, 7.64),
    ]
    if dressed:
        beds.extend(
            [
                (8.91, 2.55),
                (8.95, 6.70),
                (-0.52, 1.62),
                (-0.51, 4.03),
                (1.20, 7.66),
                (5.07, 7.66),
                (6.84, 7.65),
            ]
        )
    for x, y in beds:
        for i in range(18):
            radius = rng.uniform(0.09, 0.25)
            origin = (
                x + rng.uniform(-0.43, 0.43),
                y + rng.uniform(-0.20, 0.20),
                -0.29 + rng.uniform(0.04, 0.30),
            )
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=1, radius=radius * 0.65, location=meters(origin)
            )
            leaf = bpy.context.object
            leaf.name = f"Low rain-garden planting {i}"
            leaf.scale = (1, 0.72, rng.uniform(0.81, 1.7))
            for face in leaf.data.polygons:
                face.material_index = rng.randrange(3)
            for j in range(3):
                leaf.data.materials.append(palette[f"leaves{j}"])


def backdrop(palette: dict[str, Material], dressed: bool) -> None:
    rng = Random(206)
    sites = [(0.72, 10.25), (6.40, 10.68), (10.79, 1.05), (11.42, 5.13)]
    if dressed:
        sites.extend([(3.92, 11.42), (11.68, 3.62)])
    for count, (x, y) in enumerate(sites):
        height = rng.uniform(4.1, 4.95)
        box(
            "Park tree trunk",
            (x, y, height / 2 - 0.68),
            (0.135, 0.145, height),
            palette["wood"],
        )
        for i in range(25):
            angle = i * 2.39996
            spread = rng.uniform(0.14, 1.17)
            z = height + rng.uniform(-0.91, 0.92)
            bpy.ops.mesh.primitive_ico_sphere_add(
                subdivisions=2,
                radius=TILE * rng.uniform(0.22, 0.68),
                location=meters((x + spread * cos(angle), y + spread * sin(angle), z)),
            )
            foliage = bpy.context.object
            foliage.name = f"Terrace tree canopy {count}-{i}"
            foliage.scale = (0.92, 0.93, 1.37)
            foliage.data.materials.append(palette[f"leaves{rng.randrange(3)}"])
