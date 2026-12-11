"""Check joints between straight centerlines using integral plan coordinates."""

from itertools import combinations

from spatial_benchmark.dataset.authoring.spec import Record

Point = tuple[int, int]
Edge = tuple[Point, Point]


def side(a: Point, b: Point, p: Point) -> int:
    return (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0])


def within(a: Point, b: Point, p: Point) -> bool:
    return all(min(x, y) <= z <= max(x, y) for x, y, z in zip(a, b, p, strict=True))


def verify_pair(first: Edge, second: Edge, each: set[Point]) -> None:
    a, b = first
    c, d = second
    ab = (side(a, b, c), side(a, b, d))
    cd = (side(c, d, a), side(c, d, b))
    if ab[0] * ab[1] < 0 and cd[0] * cd[1] < 0:
        raise ValueError("Two route centerlines cross outside their shared endpoints.")
    touched = []
    for base, p, which in (
        (first, c, ab[0]),
        (first, d, ab[1]),
        (second, a, cd[0]),
        (second, b, cd[1]),
    ):
        if which == 0 and within(*base, p):
            touched.append(p)
    common = set(touched)
    if not common <= each or (len(common) > 1):
        raise ValueError(
            "The route map contains an unintended joint or overlapping segment."
        )


def verify_paths(routes: dict[str, Record]) -> None:
    vertices = {
        letter: [tuple(node) for node in data["vertices_mm"]]
        for letter, data in routes.items()
    }
    edges = {
        letter: list(zip(nodes[:-1], nodes[1:], strict=True))
        for letter, nodes in vertices.items()
    }
    for letter, segments in edges.items():
        for (first_ix, first), (second_ix, second) in combinations(
            enumerate(segments), 2
        ):
            same = {first[1]} if second_ix == first_ix + 1 else set()
            verify_pair(first, second, same)
        if any(a == b for a, b in segments) or not letter:
            raise ValueError("A route contains a collapsed segment.")
    for a, b in combinations(edges, 2):
        allowed = {vertices[a][-1]}
        if routes[a]["landing"] == routes[b]["landing"]:
            allowed.add(vertices[a][0])
        for first in edges[a]:
            for second in edges[b]:
                verify_pair(first, second, allowed)
