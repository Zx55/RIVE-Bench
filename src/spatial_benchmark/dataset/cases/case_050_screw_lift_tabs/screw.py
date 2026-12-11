"""Native profile for the uniform trapezoidal starts, end relief and wax edge."""

from math import cos, radians, sin

from .geometry import Record
from .layout import NOSE_THICKNESS

Point3 = tuple[float, float, float]


def groove_distance(theta: float, z: float, state: Record) -> float:
    count = len(state["end_starts_azimuths_deg"])
    if z >= -NOSE_THICKNESS:
        shift = 0.0
    else:
        lead = count * state["thread_pitch_m"]
        shift = 360 * state["rising_turn_sign"] * (z + NOSE_THICKNESS) / lead
    mul = 360.0 / count
    delta = theta - state["end_starts_azimuths_deg"][0] - shift
    return abs((delta + mul / 2) % mul - mul / 2)


def surface_radius(theta: float, z: float, state: Record) -> float:
    distance = groove_distance(theta, z, state)
    root, major = state["root_radius"], state["shaft_outer_radius"]
    mouth = min(1.0, max(0.0, (distance - 4.5) / 3.0))
    lead = len(state["end_starts_azimuths_deg"]) * state["thread_pitch_m"]
    axial_gap = distance * lead / 360
    thread = min(1.0, max(0.0, (axial_gap - 0.004) / 0.004))
    transition = min(1.0, max(0.0, (-z - NOSE_THICKNESS) / 0.025))
    weight = mouth * (1.0 - transition) + thread * transition

    return root + (major - root) * weight


def point(degree: float, radius: float, z: float) -> Point3:
    a = radians(degree)
    return (radius * cos(a), radius * sin(a), z)


def wax_profile(state: Record) -> list[tuple[float, float]]:
    # Positive wax transfer, sectioned in one axial plane. A phase-locked
    # symmetric section remains identical under a switch of thread hand.
    start, end = -0.29, 0.269
    leftmost = -0.247
    width = state["thread_pitch_m"]
    half_start = 0.004
    half_ramp = 0.008
    top = 0.066
    cut = 0.026
    result = [(start, top)]
    at = leftmost
    while at + half_ramp < end:
        result += [
            (at - half_ramp, top),
            (at - half_start, top - cut),
            (at + half_start, top - cut),
            (at + half_ramp, top),
        ]
        at += width
    return result + [(end, top)]


def radius_surface(
    state: Record, maximum_z: float, minimum_z: float
) -> tuple[list[Point3], list[tuple[int, ...]]]:
    ntheta = 240
    nz = max(2, int((maximum_z - minimum_z) / 0.003))
    verts = []
    for j in range(nz + 1):
        z = maximum_z + (minimum_z - maximum_z) * j / nz
        for i in range(ntheta):
            t = i * 360 / ntheta
            verts.append(point(t, surface_radius(t, z, state), z))
    faces = []
    for j in range(nz):
        for i in range(ntheta):
            a = j * ntheta + i
            b = j * ntheta + (i + 1) % ntheta
            faces.append((b, a, a + ntheta, b + ntheta))
    return verts, faces
