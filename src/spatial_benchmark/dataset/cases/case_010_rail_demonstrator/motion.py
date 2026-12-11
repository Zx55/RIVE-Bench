"""Private, renderer-independent rail motion and completion witnesses."""

from __future__ import annotations

from dataclasses import dataclass, replace
from itertools import combinations, product
from math import cos, dist, pi, sin

Point = tuple[float, float]
Edge = tuple[int, int]
State = tuple[int, int]
Run = tuple[State, State, State, State]

X = (0, 800, 2220, 3020)
Y = (-450, 450)
STOPS = tuple((x, y) for y in Y for x in X)
COMMON_EDGES = ((0, 1), (2, 3), (4, 5), (6, 7), (0, 4), (3, 7))
HOOD = (970, -665, 2050, 665)
LONGITUDINAL = ((1, 2), (5, 6))
RETURN_LOOPS = ((1, 5), (2, 6))
LOCATORS = ((-400, -900), (3400, -900), (3400, 900), (-400, 900))
PAD_RADIUS = 44
CARRIER_RADIUS = 102
CLOCK_SECONDS = 8
MAX_SPEED_MM_S = 280
WAND_GRID_PITCH = 100
TURN_RADIUS_MM = 145
STALK = 220
CONTACT_RADIUS = 48
POST = (3010, -580)


@dataclass(frozen=True)
class World:
    connector: str
    occupancies: Run
    arm_radius: int
    pads: tuple[Point, ...]
    clockwise: bool = True


BASE = World(
    connector="through",
    occupancies=((0, 7), (1, 6), (2, 5), (3, 4)),
    arm_radius=580,
    pads=((145, 120), (2620, -515), (3330, 210), (3280, -515)),
)
COUNTERPART = replace(
    BASE,
    connector="returns",
    occupancies=((0, 7), (1, 6), (5, 2), (4, 3)),
)
WORLDS = {
    "base": BASE,
    "twin": COUNTERPART,
    "omit-1": replace(BASE, occupancies=((7, 0), (6, 1), (5, 2), (4, 3))),
    "omit-2": COUNTERPART,
    "omit-3": replace(BASE, occupancies=((0, 7), (4, 3), (5, 2), (4, 3))),
    "omit-4": replace(BASE, occupancies=((0, 7), (1, 6), (0, 7), (4, 3))),
    "omit-5": replace(BASE, occupancies=((0, 7), (1, 6), (2, 5), (2, 4))),
    "omit-6": replace(BASE, clockwise=False),
    "omit-7": replace(BASE, pads=(*BASE.pads[:2], (3430, -530), BASE.pads[-1])),
}


def curved_return(start: Point, end: Point, turn_x: int) -> tuple[Point, ...]:
    x, bottom = start
    _, top = end
    radius = TURN_RADIUS_MM
    sign = 1 if turn_x > x else -1
    before_bend_x = turn_x - sign * radius
    angles = tuple(i * pi / 24 for i in range(13))
    entry = tuple(
        (before_bend_x + sign * radius * sin(a), bottom + radius * (1 - cos(a)))
        for a in angles
    )
    exit_path = tuple(
        (before_bend_x + sign * radius * cos(a), top - radius * (1 - sin(a)))
        for a in angles
    )
    return (start, *entry, *exit_path, end)


def routes(connector: str) -> dict[Edge, tuple[Point, ...]]:
    result = {edge: tuple(STOPS[node] for node in edge) for edge in COMMON_EDGES[:4]}
    result.update(
        {
            edge: curved_return(*(STOPS[node] for node in edge), turn_x)
            for edge, turn_x in zip(COMMON_EDGES[4:], (-240, 3260), strict=True)
        }
    )
    if connector == "through":
        result.update(
            {edge: tuple(STOPS[node] for node in edge) for edge in LONGITUDINAL}
        )
    else:
        result.update(
            {
                edge: curved_return(*(STOPS[node] for node in edge), turn_x)
                for edge, turn_x in zip(RETURN_LOOPS, (1210, 1810), strict=True)
            }
        )
    return result


def path_for(
    track: dict[Edge, tuple[Point, ...]], start: int, end: int
) -> tuple[Point, ...]:
    if start == end:
        return (STOPS[start],)
    if (start, end) in track:
        return track[start, end]
    return track[end, start][::-1]


def possible_moves(connector: str, state: State) -> list[State]:
    track = routes(connector)
    allowed = [
        [v for v in range(len(STOPS)) if u == v or tuple(sorted((u, v))) in track]
        for u in state
    ]
    return [
        (left, right)
        for left, right in product(*allowed)
        if left != right and (left, right) != state[::-1]
    ]


def complete_runs(
    connector: str, initial: State, observed: tuple[State | None, ...]
) -> list[tuple[State, ...]]:
    paths: list[tuple[State, ...]] = [(initial,)]
    for occupancy in observed:
        paths = [
            (*sequence, candidate)
            for sequence in paths
            for candidate in possible_moves(connector, sequence[-1])
            if occupancy is None or sorted(occupancy) == sorted(candidate)
        ]
    return paths


def arclength(path: tuple[Point, ...]) -> float:
    return sum(dist(a, b) for a, b in zip(path[:-1], path[1:], strict=True))


def at_fraction(path: tuple[Point, ...], fraction: float) -> tuple[float, float]:
    remaining = fraction * arclength(path)
    for a, b in zip(path[:-1], path[1:], strict=True):
        size = dist(a, b)
        if remaining <= size:
            ratio = remaining / size
            return a[0] + (b[0] - a[0]) * ratio, a[1] + (b[1] - a[1]) * ratio
        remaining -= size
    return float(path[-1][0]), float(path[-1][1])


def certify_run(world: World) -> list[dict[str, object]]:
    track = routes(world.connector)
    checks = []
    for origin, destination in zip(
        world.occupancies[:-1], world.occupancies[1:], strict=True
    ):
        assert destination in possible_moves(world.connector, origin)
        first, second = (
            path_for(track, a, b) for a, b in zip(origin, destination, strict=True)
        )
        lengths = arclength(first), arclength(second)
        samples = 160
        separation = min(
            dist(at_fraction(first, i / samples), at_fraction(second, i / samples))
            for i in range(samples + 1)
        )
        center_lower = separation - sum(lengths) / (2 * samples)
        # A 3 mm reserve covers both chord gaps and changes in arc-length parametrization.
        center_lower -= 3
        # Two 2 s ramps and a 4 s cruise give 6 s at equivalent peak speed.
        peak_speed = (max(lengths) + 1) / (CLOCK_SECONDS - 2)
        assert peak_speed < MAX_SPEED_MM_S
        assert center_lower > 2 * CARRIER_RADIUS
        checks.append(
            {
                "from": origin,
                "to": destination,
                "paths_mm": [first, second],
                "length_mm": lengths,
                "position_sample_count": samples + 1,
                "peak_speed_upper_mm_s": peak_speed,
                "body_separation_lower_mm": center_lower - 2 * CARRIER_RADIUS,
            }
        )
    return checks


def cross(a: Point, b: Point) -> float:
    return a[0] * b[1] - a[1] * b[0]


def norm_sq(p: Point) -> float:
    return p[0] ** 2 + p[1] ** 2


def after_home(p: Point) -> int:
    return 0 if p[1] > 0 or p[1] == 0 and p[0] >= 0 else 1


def sweep_clear(center: Point, pad: Point, clockwise: bool) -> bool:
    q = (POST[0] - center[0], POST[1] - center[1])
    t = (pad[0] - center[0], pad[1] - center[1])

    def ray_clear(v: Point) -> bool:
        dot = v[0] * q[0] + v[1] * q[1]
        return (
            norm_sq(q) > CONTACT_RADIUS**2
            if dot <= 0
            else cross(q, v) ** 2 > CONTACT_RADIUS**2 * norm_sq(v)
        )

    if norm_sq(q) > (STALK + CONTACT_RADIUS) ** 2:
        return dist((0, 0), q) > dist((0, 0), t) + CONTACT_RADIUS or ray_clear(t)
    # Reflect Y to order clockwise angles from the parked +X direction.
    if clockwise:
        q, t = (q[0], -q[1]), (t[0], -t[1])
    qa, ta = after_home(q), after_home(t)
    between = qa < ta or (qa == ta and cross(q, t) >= 0)
    if between:
        return False

    return ray_clear((1, 0)) and ray_clear(t)


def verdict(world: World) -> dict[str, object]:
    center = STOPS[world.occupancies[-1][0]]
    for first, second in combinations(world.pads, 2):
        assert dist(first, second) > 2 * PAD_RADIUS
    distances = {
        label: dist(center, pad) for label, pad in zip("ABCD", world.pads, strict=True)
    }
    sw = {
        label: sweep_clear(center, target, world.clockwise)
        for label, target in zip("ABCD", world.pads, strict=True)
    }
    answer = "".join(
        label
        for label, distance in distances.items()
        if distance <= world.arm_radius and sw[label]
    )
    return {
        "endpoint_stop": world.occupancies[-1][0],
        "endpoint_mm": center,
        "options_distance_mm": distances,
        "sweep_clear": sw,
        "reach_only_answer": "".join(
            c for c, r in distances.items() if r <= world.arm_radius
        ),
        "option_margins_mm": {
            label: world.arm_radius - value for label, value in distances.items()
        },
        "answer": answer,
    }


def role_observation(world: World, role: int) -> object:
    if role == 1:
        return world.occupancies[0]
    if role == 2:
        return world.connector
    if role in (3, 4, 5):
        return sorted(world.occupancies[role - 2])
    if role == 6:
        return [world.arm_radius, world.clockwise]
    return world.pads


def validate() -> dict[str, object]:
    runs = complete_runs(BASE.connector, BASE.occupancies[0], BASE.occupancies[1:])
    assert runs == [BASE.occupancies]
    results: dict[str, object] = {}
    for name, world in WORLDS.items():
        results[name] = {
            "role_observations": {
                str(role): role_observation(world, role) for role in range(1, 8)
            },
            "transition_checks": certify_run(world),
            "reach": verdict(world),
        }
        if name.startswith("omit-"):
            omitted = int(name[-1])
            assert omitted in range(1, 8)
            assert all(
                role_observation(world, role) == role_observation(BASE, role)
                for role in range(1, 8)
                if role != omitted
            )
            assert role_observation(world, omitted) != role_observation(BASE, omitted)
            assert verdict(world)["answer"] != verdict(BASE)["answer"]

    return {"fully_observed_ordered_runs": runs, "worlds": results}
