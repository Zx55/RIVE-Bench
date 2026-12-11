"""Audit the exact generated slab, core cylinder meshes, and finite motions."""

from fractions import Fraction
from math import hypot

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record

from spatial_benchmark.dataset.cases.case_054_conservation_cradle.geometry import (
    verdict,
)
from spatial_benchmark.dataset.cases.case_054_conservation_cradle.mesh import Scene
from spatial_benchmark.dataset.cases.case_054_conservation_cradle.model import (
    ROLLER,
    pad,
)

PLATE_FIELDS = [1150, 840, 110, 115, 258, 592, 320, 589, 30]


def source_numbers(world: Record) -> Record:
    def values(pair: tuple[float, ...] | list[float]) -> list[int]:
        return [int(round(1000 * x)) for x in pair]

    a, b = world["plate_half_extents_m"]
    plate = values(
        (
            a,
            b,
            world["plate_corner_chamfer_m"],
            world["roller_radius_m"],
            0.258,
            0.592,
            0.320,
            0.589,
            0.030,
        )
    )
    if plate != PLATE_FIELDS:
        raise ValueError(
            "Native plate and cylinder dimensions differ from the reviewed cradle."
        )
    data = {
        "scale": 1,
        "west": values((world["old"]["west_y"],))[0],
        "south": values((world["old"]["south_x"],))[0],
        "plate": plate,
        "options": {label: values(row) for label, row in world["choices"].items()},
    }
    return data


def physical_tangencies(world: Record) -> dict[str, Record]:
    half = tuple(world["plate_half_extents_m"])
    x, y = half
    chamfer = world["plate_corner_chamfer_m"]
    r = world["roller_radius_m"]
    checks = {}
    for label, (east, north) in world["choices"].items():
        side_rows = (
            ("west", 0, -1, world["old"]["west_y"], -y, y - chamfer),
            ("south", 1, -1, world["old"]["south_x"], -x, x),
            ("right", 0, 1, east, -y, y),
            ("top", 1, 1, north, -x + chamfer, x),
        )
        stops = {}
        roller_centers = []
        for name, axis, sign, pos, low, high in side_rows:
            if not low < pos < high:
                raise ValueError(
                    "Roller axis projects beyond its retained straight edge."
                )
            geometry = Scene()
            pad(geometry, (0.0, 0.0), half, name, pos, r)
            main = [p for p in geometry.surfaces if p.color == ROLLER]
            if len(main) != 1:
                raise ValueError("The photographed pad needs one cylindrical sleeve.")
            vertices = np.array(main[0].vertices)
            edge = half[axis]
            r_boundary = sign * vertices[:, axis] - edge
            if abs(r_boundary.min()) > 2e-12 or abs(r_boundary.max() - 2 * r) > 2e-12:
                raise ValueError("The generated sleeve loses tangent separation.")
            tangencies = vertices[np.abs(r_boundary) < 1e-12]
            if len(tangencies) != 2 or not np.allclose(
                tangencies[:, 1 - axis], pos, atol=1e-12
            ):
                raise ValueError(
                    "The native roller polygon lost its exact tangent generator."
                )
            vz = (float(vertices[:, 2].min()), float(vertices[:, 2].max()))
            if not 0.258 < vz[0] < vz[1] < 0.592:
                raise ValueError("The sidewall does not cover the roller sleeve.")
            nonface = [p for p in geometry.surfaces if p.color != ROLLER]
            clearance = min(
                sign * vertex[axis] - edge
                for part in nonface
                if not part.smooth
                for vertex in part.vertices
            )
            upper_hardware_clearance = min(
                sign * vertex[axis] - edge
                for part in nonface
                if part.smooth
                for vertex in part.vertices
            )
            if upper_hardware_clearance <= 0:
                raise ValueError(
                    "A rim cover touches the stone away from the roller flank."
                )
            if clearance <= 0.06:
                raise ValueError("Hardware housing is too near the stone side.")
            position = np.mean(vertices[:, :2], axis=0)
            roller_centers.append(position)
            stops[name] = {
                "center_m": position.tolist(),
                "tangency_height_span_m": list(vz),
                "least_side_violation_m": float(r_boundary.min()),
                "actual_tangent_mesh_vertex_count": len(tangencies),
                "straight_edge_end_margin_m": min(pos - low, high - pos),
                "mount_to_stone_face_margin_m": clearance,
                "upper_rim_to_stone_face_margin_m": upper_hardware_clearance,
            }
        corners = [
            hypot(*(p - q))
            for i, p in enumerate(roller_centers)
            for q in roller_centers[i + 1 :]
        ]
        if min(corners) <= 2 * r:
            raise ValueError("Two roller cores overlap.")
        checks[label] = {
            "contacts": stops,
            "least_roller_pair_margin_m": min(corners) - 2 * r,
        }
    return checks


def small_move(world: Record, letter: str) -> Record:
    q = source_numbers(world)
    half_x, half_y, _, radius, *_ = q["plate"]
    left, bottom = q["west"], q["south"]
    right, top = q["options"][letter]
    status = verdict(left, bottom, right, top)
    if status["jammed"]:
        raise ValueError("No initial screw for the locked cage.")
    sign = status["witness"]["twist"][2]
    dx = sign * (left + right)
    dy = -sign * (bottom + top)
    # Half-angle parameter s grows from 0 to .01 with tangential
    # center translation s*(dx,dy). All four disk support gaps grow initially.
    panels = (
        ((-1, 0), (-half_x - radius, left), half_x + radius),
        ((1, 0), (half_x + radius, right), half_x + radius),
        ((0, -1), (bottom, -half_y - radius), half_y + radius),
        ((0, 1), (top, half_y + radius), half_y + radius),
    )
    results = []
    for (nx, ny), (px, py), support in panels:
        cross = (-ny, nx)
        dot = nx * dx + ny * dy
        normal_witness = 2 * sign * (cross[0] * px + cross[1] * py) - dot
        quad = -2 * support - 2 * sign * (cross[0] * dx + cross[1] * dy)
        cube = dot
        guard = 10000 * normal_witness - 100 * abs(quad) - abs(cube)
        if guard <= 0:
            raise ValueError("The local rigid screw arc lacks a uniform strict gap.")
        s = Fraction(1, 100)
        gap = (normal_witness * s + quad * s * s + cube * s * s * s) / (1 + s * s)
        if gap <= 0:
            raise ValueError("A complete round roller reaches the finite pose.")
        results.append(
            {
                "gap_coefficient_numerators_mm": [normal_witness, quad, cube],
                "path_guard_10k_mm": guard,
                "endpoint_clearance_mm": float(gap),
            }
        )
    return {
        "lean_finite_parameters": [9999, sign * 200, 10001, dx, dy, 100],
        "small_positive_half_angle_to": ".01",
        "screw_mm": results,
    }
