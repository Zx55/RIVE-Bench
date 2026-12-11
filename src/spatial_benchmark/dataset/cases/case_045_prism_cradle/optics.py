"""Finite wedge and baffle ray trace in bench millimetres."""

from dataclasses import dataclass
from itertools import product
from math import hypot, radians, sqrt, tan
from typing import Self

import numpy as np

from .layout import (
    BAFFLE_APERTURE_RADIUS,
    BAFFLE_HALF_THICKNESS,
    BAFFLE_Z,
    ENTRY_Z,
    REFERENCE,
    Record,
)

Point3 = tuple[float, float, float]
PORT_RAYS = ("NW", "NE", "SW", "SE", REFERENCE)
AIR = 1.0
BEAM_RADIUS = 0.22
DIFFUSER_SIGMA = 1.95


@dataclass(frozen=True)
class Face:
    point: Point3
    normal: Point3
    name: str


@dataclass(frozen=True)
class Wedge:
    center: tuple[float, float]
    axis: tuple[float, float]
    half_width: float
    height: float
    slope: float
    index: float

    def local(self: Self, a: float, b: float, z: float) -> Point3:
        x, y = self.center
        dx, dy = self.axis
        return (x + a * dx - b * dy, y + a * dy + b * dx, z)

    def corners(self: Self) -> tuple[Point3, ...]:
        half = self.half_width
        xy = ((-half, -half), (half, -half), (half, half), (-half, half))
        return tuple(self.local(a, b, ENTRY_Z) for a, b in xy) + tuple(
            self.local(a, b, ENTRY_Z + self.height + a * self.slope) for a, b in xy
        )

    def surfaces(self: Self) -> tuple[Face, ...]:
        x, y = self.center
        dx, dy = self.axis
        n = sqrt(1 + self.slope**2)
        r = self.half_width
        return (
            Face((x, y, ENTRY_Z), (0.0, 0.0, -1.0), "entry"),
            Face(
                (x, y, ENTRY_Z + self.height),
                (-self.slope * dx / n, -self.slope * dy / n, 1 / n),
                "sloped_exit",
            ),
            Face(self.local(r, 0, ENTRY_Z), (dx, dy, 0.0), "thick_edge"),
            Face(self.local(-r, 0, ENTRY_Z), (-dx, -dy, 0.0), "thin_edge"),
            Face(self.local(0, r, ENTRY_Z), (-dy, dx, 0.0), "side_positive"),
            Face(self.local(0, -r, ENTRY_Z), (dy, -dx, 0.0), "side_negative"),
        )


def make_wedges(layout: Record, world: Record, phase: str) -> dict[str, Wedge]:
    result = {}
    for port in PORT_RAYS:
        if port == REFERENCE:
            center, direction = layout["reference_input"], [1, 0]
        else:
            center = layout["port_centers"][port]
            direction = world["banks"][phase][port]
        length = hypot(*direction)
        result[port] = Wedge(
            tuple(center),
            (direction[0] / length, direction[1] / length),
            layout["wedge_footprint"] / 2,
            layout["wedge_center_thickness"],
            tan(radians(layout["wedge_angle_degrees"])),
            layout["nominal_index"],
        )
    return result


def interface(
    ray: np.ndarray, normal: np.ndarray, n_in: float, n_out: float
) -> tuple[np.ndarray | None, np.ndarray, float]:
    """Return transmitted/reflected rays and a conservative polarized power bound."""
    cosine = float(np.dot(ray, normal))
    reflected = ray - 2 * cosine * normal
    tangent = (n_in / n_out) * (ray - cosine * normal)
    square = 1.0 - float(np.dot(tangent, tangent))
    if square <= 0:
        return None, reflected, 1.0
    refracted_cosine = sqrt(square)
    transmitted = tangent + refracted_cosine * normal
    rs = (
        (n_in * cosine - n_out * refracted_cosine)
        / (n_in * cosine + n_out * refracted_cosine)
    ) ** 2
    rp = (
        (n_in * refracted_cosine - n_out * cosine)
        / (n_in * refracted_cosine + n_out * cosine)
    ) ** 2
    return transmitted, reflected, max(rs, rp)


def hit_plane(position: Point3, ray: Point3, z: float) -> Point3 | None:
    if abs(ray[2]) <= 1e-9 or (z - position[2]) / ray[2] < 0:
        return None
    length = (z - position[2]) / ray[2]
    return tuple(p + length * v for p, v in zip(position, ray, strict=True))


def trace_glass(wedge: Wedge, ox: float, oy: float) -> list[Record]:
    ray = np.array((0.0, 0.0, 1.0))
    x, y = wedge.center
    entry = np.array((x + ox, y + oy, ENTRY_Z))
    transmitted, backwards, front_reflection = interface(
        ray, np.array((0.0, 0.0, 1.0)), AIR, wedge.index
    )
    if transmitted is None:
        raise ValueError("Normal incidence must enter the wedge.")
    sequence = []
    outgoing = [
        {
            "exit": "entry",
            "bounces": 1,
            "point": entry.tolist(),
            "ray": backwards.tolist(),
            "power_upper": front_reflection,
        }
    ]
    current, inside, upper = entry, transmitted, 1.0
    for step in range(14):
        crossings = []
        for face in wedge.surfaces():
            normal = np.array(face.normal)
            speed = float(np.dot(inside, normal))
            if speed <= 1e-9:
                continue
            time = float(np.dot(np.array(face.point) - current, normal) / speed)
            if time > 1e-7:
                crossings.append((time, face))
        if not crossings:
            raise ValueError("An internal ray escaped the finite glass cell.")
        time, face = min(crossings, key=lambda row: row[0])
        sequence.append(face.name)
        current = current + time * inside
        refracted, reflected, bound = interface(
            inside, np.array(face.normal), wedge.index, AIR
        )
        if refracted is not None:
            outgoing.append(
                {
                    "exit": face.name,
                    "bounces": step,
                    "point": current.tolist(),
                    "ray": refracted.tolist(),
                    "power_upper": upper,
                    "surface_sequence": tuple(sequence),
                }
            )
        upper *= bound
        if upper < 1e-7:
            break
        inside = reflected
    if upper >= 1e-7:
        outgoing.append({"exit": "unresolved_tail", "power_upper": upper})
    return outgoing


def blocked_xy(point: Point3, apertures: dict[str, tuple[float, float]]) -> bool:
    x, y, _ = point
    if not (-109 < x < 205 and -107 < y < 107):
        return False
    # Entry and exit of the actual black aperture mask are checked separately.
    return all(
        hypot(x - a, y - b) > BAFFLE_APERTURE_RADIUS for a, b in apertures.values()
    )


def classify_path(
    ray: Record, screen: float, apertures: dict[str, tuple[float, float]]
) -> Record:
    if ray["exit"] == "unresolved_tail":
        return {
            "reason": "bounded unresolved power",
            "power_upper": ray["power_upper"],
            "signature": (),
        }
    first = hit_plane(ray["point"], ray["ray"], BAFFLE_Z - BAFFLE_HALF_THICKNESS)
    second = hit_plane(ray["point"], ray["ray"], BAFFLE_Z + BAFFLE_HALF_THICKNESS)
    hit = hit_plane(ray["point"], ray["ray"], screen)
    result = {
        "baffle_xy": first[:2] if first is not None else None,
        "hit": hit,
        "power_upper": ray["power_upper"],
        "face": ray["exit"],
        "bounces": ray["bounces"],
        "signature": ray.get("surface_sequence", ("entry_front",)),
    }
    if hit is None:
        return result | {"reason": "downward to black housing"}
    if first is not None and second is not None:
        if blocked_xy(first, apertures) or blocked_xy(second, apertures):
            return result | {"reason": "absorbed by aperture mask"}
    x0, y0, _ = ray["point"]
    x, y, _ = hit
    if (x0 < 95 < x) or (x < 95 < x0):
        return result | {"reason": "absorbed by reference partition"}
    if -90 <= x <= 92 and -89 <= y <= 89:
        return result | {"reason": "main screen"}
    if 103 <= x <= 202 and -89 <= y <= 89:
        return result | {"reason": "reference screen"}
    return result | {"reason": "misses receiving panes"}


def guard_bundle(
    rows: list[list[Record]],
    aperture_centers: dict[str, tuple[float, float]],
    port: str,
) -> Record:
    """Check the entire square containing the finite circular input footprint."""
    center, *vertices = rows

    def signature(ray: Record) -> tuple[tuple[str, ...], str]:
        return ray["signature"], ray["reason"]

    if any(
        list(map(signature, row)) != list(map(signature, center)) for row in vertices
    ):
        raise ValueError(
            "Specular paths change surface sequence over the beam footprint."
        )

    min_primary = 1000.0
    min_ghost = 1000.0
    for i, ray in enumerate(center):
        if i == 1:
            ax, ay = aperture_centers[port]
            radii = [
                hypot(px - ax, py - ay)
                for record in vertices
                for px, py in (record[i]["baffle_xy"],)
            ]
            min_primary = BAFFLE_APERTURE_RADIUS - max(radii) - 0.5
            if min_primary < 0:
                raise ValueError("Primary footprint lacks aperture clearance.")
        elif ray["reason"] == "absorbed by aperture mask":
            pts = [record[i]["baffle_xy"] for record in vertices]
            lo = [min(point[axis] for point in pts) for axis in (0, 1)]
            hi = [max(point[axis] for point in pts) for axis in (0, 1)]
            if not (-109 < lo[0] <= hi[0] < 205 and -107 < lo[1] <= hi[1] < 107):
                raise ValueError("Ghost footprint falls outside the drilled plate.")
            margin = min(
                hypot(max(lo[0] - x, 0, x - hi[0]), max(lo[1] - y, 0, y - hi[1]))
                - BAFFLE_APERTURE_RADIUS
                for x, y in aperture_centers.values()
            )
            min_ghost = min(min_ghost, margin)
            if margin < 0.5:
                raise ValueError(
                    "Specular ghost footprint approaches an open baffle hole."
                )
    return {
        "primary_guard_mm": min_primary,
        "nearest_reflected_bundle_to_bore_mm": min_ghost,
        "affine_input_square_mm": [-BEAM_RADIUS, BEAM_RADIUS],
    }


def ray_report(layout: Record, world: Record, phase: str) -> Record:
    wedges = make_wedges(layout, world, phase)
    screen = (
        ENTRY_Z
        + layout["wedge_center_thickness"]
        + layout["card_height_above_glass_exit"]
    )
    center_rays = {
        port: trace_glass(wedge, 0.0, 0.0)[1] for port, wedge in wedges.items()
    }
    aperture_centers = {}
    for port, ray in center_rays.items():
        point = hit_plane(ray["point"], ray["ray"], BAFFLE_Z)
        if point is None:
            raise ValueError("The primary ray misses the aperture layer.")
        aperture_centers[port] = point[:2]

    ray_sets = {}
    for port, wedge in wedges.items():
        rows = []
        for x, y in ((0.0, 0.0), *product((-BEAM_RADIUS, BEAM_RADIUS), repeat=2)):
            traces = trace_glass(wedge, x, y)
            rows.append(
                [classify_path(ray, screen, aperture_centers) for ray in traces]
            )
        primary = rows[0][1]
        desired = "reference screen" if port == REFERENCE else "main screen"
        if any(sample[1]["reason"] != desired for sample in rows):
            raise ValueError("The physical beam bundle misses its receiving pane.")
        ghosts = [
            record
            for sample in rows
            for index, record in enumerate(sample)
            if index != 1
        ]
        admitted = [
            record["power_upper"]
            for record in ghosts
            if record["reason"]
            in {"main screen", "reference screen", "bounded unresolved power"}
        ]
        max_admitted = max(admitted, default=0.0)
        if max_admitted > 0.00001:
            raise ValueError(
                f"A plausible specular ghost reaches a pane: {phase} {port} {max_admitted}."
            )
        nominal = [
            0.0 if abs(float(v)) < 1e-6 else round(float(v), 5) for v in primary["hit"]
        ]
        ray_sets[port] = {
            "primary_hit_xyz_mm": nominal,
            "primary_path_xyz_mm": [center_rays[port]["point"], nominal],
            "aperture_center_xy_mm": list(aperture_centers[port]),
            "aperture_beam_radius_mm": BEAM_RADIUS,
            "uncoated_specular_ghost_fraction_upper": max_admitted,
            "center_path_classifications": rows[0],
            "finite_bundle_guard": guard_bundle(rows, aperture_centers, port),
        }
    return {
        "phase": phase,
        "receiver_z_mm": screen,
        "affine_beam_witness_count": 5,
        "apertures": {key: list(point) for key, point in aperture_centers.items()},
        "ports": ray_sets,
        "reference_partition_x_mm": 95.0,
        "baffle_z_mm": BAFFLE_Z,
        "screen_psf_sigma_mm": DIFFUSER_SIGMA,
    }
