"""Rigid stand parts, pot rims and physically transferred contact marks."""

from collections.abc import Mapping, Sequence
from math import cos, pi, sin, tau
from typing import TypeAlias

import bpy
from bpy.types import Material, Object

from spatial_benchmark.blender.objects import cube, cylinder
from spatial_benchmark.dataset.cases.case_033_potting_stand.layout import (
    FEET,
    FOOT_BORE_CM,
    FOOT_RADIUS_CM,
    HANGING_RING_BORE_CM,
    HANGING_RING_RADIUS_CM,
    POT_CENTERS,
    SCALE,
    Placement,
    at_height,
    on_table,
)

Pair: TypeAlias = tuple[float, float]
XYZ: TypeAlias = tuple[float, float, float]
IDENTITY = 0.0
TOP_Z = 0.88
ROLLED_DATUM_Z = 0.194


def turn(
    name: str,
    position: XYZ,
    profile: Sequence[Pair],
    material: Material,
    scallop: float = IDENTITY,
) -> Object:
    segments = 96
    angles = [tau * i / segments for i in range(segments)]
    vertices = [
        (
            radius * cos(a) * (1 + scallop * sin(13 * a + 0.6)),
            radius * sin(a) * (1 + scallop * sin(13 * a + 0.6)),
            z,
        )
        for radius, z in profile
        for a in angles
    ]
    faces = []
    for i in range(len(profile)):
        start = i * segments
        other = ((i + 1) % len(profile)) * segments
        for j in range(segments):
            after = (j + 1) % segments
            faces.append((start + j, start + after, other + after, other + j))

    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(vertices, [], faces)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = position
    obj.data.materials.append(material)
    for face in obj.data.polygons:
        face.use_smooth = scallop == IDENTITY
    return obj


def tabletop(surfaces: Mapping[str, Material]) -> None:
    seams = (-0.60, -0.46, -0.25, -0.16, 0.105, 0.23, 0.42, 0.60)
    for number, (lo, hi) in enumerate(zip(seams, seams[1:]), 1):
        mat = "pale_wood" if number % 3 == 0 else "wood"
        cube(
            f"Potting table plank {number}",
            (0, -(lo + hi) / 2, TOP_Z - 0.022),
            (1.6, hi - lo - 0.0015, 0.044),
            surfaces[mat],
            0.001,
        )
    for x in (-0.72, 0.72):
        cube(
            "Cedar table apron",
            (x, 0, TOP_Z - 0.104),
            (0.053, 1.18, 0.11),
            surfaces["dark_wood"],
            0.006,
        )
        for y in (-0.52, 0.52):
            cube(
                "Potting bench leg",
                (x, y, TOP_Z / 2 - 0.05),
                (0.075, 0.075, TOP_Z - 0.10),
                surfaces["dark_wood"],
                0.004,
            )


def pots(surfaces: Mapping[str, Material]) -> None:
    profile = (
        (0.001, 0.000),
        (0.060, 0.000),
        (0.068, 0.005),
        (0.072, 0.016),
        (0.079, 0.062),
        (0.092, 0.113),
        (0.099, 0.127),
        (0.100, 0.134),
        (0.099, 0.141),
        (0.094, 0.144),
        (0.087, 0.143),
        (0.084, 0.136),
        (0.083, 0.127),
        (0.073, 0.091),
        (0.062, 0.047),
        (0.056, 0.030),
        (0.001, 0.030),
    )
    for name, p in POT_CENTERS.items():
        turn(f"Pot {name}", at_height(p, TOP_Z), profile, surfaces[name])
        cylinder(
            f"Pot {name} bore base",
            at_height(p, TOP_Z + 0.029),
            0.008,
            0.002,
            surfaces[name],
        )


def impressions(placement: Placement, surface: Material) -> list[Object]:
    radius = FOOT_RADIUS_CM / 100
    bore = FOOT_BORE_CM / 100
    marks = []
    for i, p in enumerate(FEET, 1):
        x, y = (value / SCALE for value in on_table(placement.rotation, p))
        mark = turn(
            f"Wet contact {i}",
            at_height((x, y), TOP_Z + 0.0005),
            ((bore, 0), (radius, 0), (radius, 0.00008), (bore, 0.00008)),
            surface,
            0.025,
        )
        marks.append(mark)
    return marks


def stand(placement: Placement, mat: Mapping[str, Material]) -> list[Object]:
    """Build the right-way-up fixture with contact faces at z=0, then flip it."""
    parts = []
    for i, y in enumerate((-0.267, -0.160, -0.053, 0.053, 0.160, 0.267)):
        key = "pale_wood" if i in {1, 5} else "wood"
        parts.append(
            cube(
                f"Riser slat {i}", (0, y, 0.134), (0.74, 0.102, 0.024), mat[key], 0.003
            )
        )
    for x in (-0.254, 0.256):
        parts.append(
            cube(
                "Riser longitudinal brace",
                (x, 0, 0.103),
                (0.164, 0.616, 0.039),
                mat["dark_wood"],
                0.003,
            )
        )
        for y in (-0.274, 0.243):
            parts.append(
                cylinder(
                    "Riser countersunk fixing",
                    (x, y, 0.081),
                    0.008,
                    0.004,
                    mat["copper"],
                )
            )
    parts.append(
        cube(
            "Riser rear spreader brace",
            (0, -0.279, 0.104),
            (0.36, 0.069, 0.036),
            mat["dark_wood"],
            0.003,
        )
    )
    r, b = FOOT_RADIUS_CM / 100, FOOT_BORE_CM / 100
    profile = (
        (b, 0),
        (r, 0),
        (r, 0.007),
        (0.027, 0.013),
        (0.024, 0.073),
        (0.026, 0.084),
        (0.006, 0.084),
        (0.006, 0.014),
        (b, 0.010),
    )
    for i, p in enumerate(FEET, 1):
        parts.append(
            turn(f"Hollow rubber foot {i}", at_height(p, 0), profile, mat["rubber"])
        )
        parts.append(
            cylinder(
                f"Recessed foot fastening {i}",
                at_height(p, 0.017),
                b - 0.003,
                0.002,
                mat["steel"],
            )
        )

    center = at_height(placement.clasp, 0.078)
    parts.append(
        cube(
            "Brass eye backing leaf",
            (center[0], center[1], 0.082),
            (0.039, 0.032, 0.006),
            mat["bronze"],
            0.003,
        )
    )
    r, b = HANGING_RING_RADIUS_CM / 100, HANGING_RING_BORE_CM / 100
    parts.append(
        turn(
            "Brass hanging ring",
            center,
            ((b, -0.004), (r, -0.004), (r, 0), (b, 0)),
            mat["brass"],
        )
    )
    for dx in (-0.0157, 0.0157):
        parts.append(
            cylinder(
                "Brass eye fixing",
                (center[0] + dx, center[1], 0.077),
                0.0026,
                0.003,
                mat["steel"],
            )
        )

    parent = bpy.data.objects.new("Physically rolled potting stand", None)
    bpy.context.collection.objects.link(parent)
    for obj in parts:
        obj.parent = parent
    parent.location.z = ROLLED_DATUM_Z
    parent.rotation_euler.y = pi
    return parts
