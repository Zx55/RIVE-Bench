"""Check straight sweeps, in-place turns, and compulsory cuts along both routes."""

from decimal import Decimal
from math import ceil, floor, isqrt
from typing import NamedTuple

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.terms import millimetres

OPTION_PAIRS = {
    "A": ("yellow", "kitchen"),
    "B": ("yellow", "copy"),
    "C": ("blue", "kitchen"),
    "D": ("blue", "copy"),
}

Point = tuple[int, int]


class Bounds(NamedTuple):
    left: int
    bottom: int
    right: int
    top: int


def route_paths(start_x: int, stock_y: int) -> dict[str, tuple[Point, ...]]:
    shared = ((start_x, stock_y), (start_x, -3150), (0, -3150), (0, -620))
    end = ((0, 6970), (0, 7700))
    return {
        "kitchen": (*shared, (1100, -620), (1100, 6970), *end),
        "copy": (
            *shared,
            (-1080, -620),
            (-1080, 2560),
            (-3180, 2560),
            (-3180, 6970),
            *end,
        ),
    }


def aperture_widths(layout: Record) -> dict[str, int]:
    partitions = {wall["id"]: wall for wall in layout["partitions"]}
    names = {"dispatch-throat"} | set().union(
        *map(set, layout["branch_doors"].values())
    )
    widths = {}
    for name in names:
        opening = partitions[name]["opening"]
        if opening["bottom"] != 0 or opening["top"] <= layout["cart_top"]:
            raise ValueError(f"The {name} opening needs a clear floor and lintel.")
        left, right = (Decimal(str(x)) for x in opening["jamb_centres"])
        widths[name] = millimetres(
            float(right - left - Decimal(str(opening["jamb_width"])))
        )
    return widths


def footprint(box: Record) -> Bounds:
    x, y, _ = (Decimal(str(coord)) * 1000 for coord in box["center"])
    w, depth, _ = (Decimal(str(size)) * 1000 / 2 for size in box["size"])
    return Bounds(floor(x - w), floor(y - depth), ceil(x + w), ceil(y + depth))


def gate_crossing(path: tuple[Point, ...], wall: Record) -> tuple[int, Decimal]:
    normal = 1 if wall["axis"] == "x" else 0
    lateral = 1 - normal
    plane = sum(Decimal(str(edge)) for edge in wall["depth"]) * 500
    opening = wall["opening"]
    half_jamb = Decimal(str(opening["jamb_width"])) * 500
    left, right = (Decimal(str(edge)) * 1000 for edge in opening["jamb_centres"])
    crossings = [
        (index, abs(plane - start[normal]))
        for index, (start, end) in enumerate(zip(path, path[1:]))
        if min(start[normal], end[normal]) < plane < max(start[normal], end[normal])
        and start[lateral] == end[lateral]
        and left + half_jamb < start[lateral] < right - half_jamb
    ]
    if len(crossings) != 1:
        raise ValueError(f"The route must cross the {wall['id']} opening exactly once.")
    return crossings[0]


def signed_gap(left: Bounds, right: Bounds) -> int:
    return max(
        left.left - right.right,
        right.left - left.right,
        left.bottom - right.top,
        right.bottom - left.top,
    )


def sweeps(
    path: tuple[Point, ...], width: int, length: int, radius: int
) -> list[Bounds]:
    parts = []
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        if (x0 == x1) == (y0 == y1):
            raise ValueError(
                "A cart witness segment must be nonempty and axis-aligned."
            )
        hx, hy = (length // 2, width // 2) if y0 == y1 else (width // 2, length // 2)
        parts.append(
            Bounds(
                min(x0, x1) - hx, min(y0, y1) - hy, max(x0, x1) + hx, max(y0, y1) + hy
            )
        )
    parts.extend(
        Bounds(x - radius, y - radius, x + radius, y + radius) for x, y in path[1:-1]
    )
    return parts


def check_world(layout: Record, dressed: bool) -> Record:
    boxes = layout["boxes"] + (layout["background_props"] if dressed else [])
    walls = {
        box["id"]: footprint(box)
        for box in boxes
        if box["kind"] != "floor"
        and box["center"][2] - box["size"][2] / 2 < layout["cart_top"]
    }
    widths = aperture_widths(layout)
    partitions = {wall["id"]: wall for wall in layout["partitions"]}
    length = millimetres(layout["cart_length"])
    stock_y = millimetres(layout["stock_y"])
    carts = {cart["id"]: cart for cart in layout["carts"]}
    parked = {
        name: footprint(
            {
                "center": (cart["x"], layout["stock_y"], 0),
                "size": (cart["width"], layout["cart_length"], layout["cart_top"]),
            }
        )
        for name, cart in carts.items()
    }

    reports = {}
    for name, cart in carts.items():
        width = millimetres(cart["width"])
        if width % 2 or length % 2:
            raise ValueError("Use exact integer half-extents for the swept cart.")
        radius = (isqrt(width**2 + length**2 - 1) + 2) // 2
        fixed = walls | {
            other: bounds for other, bounds in parked.items() if other != name
        }
        routes = {}
        for branch, path in route_paths(millimetres(cart["x"]), stock_y).items():
            gates = ("dispatch-throat", *layout["branch_doors"][branch])
            crossings = [gate_crossing(path, partitions[gate]) for gate in gates]
            if crossings != sorted(set(crossings)):
                raise ValueError(
                    f"The {branch} witness crosses its openings out of order."
                )
            gate = min(gates, key=widths.__getitem__)
            sweep = sweeps(path, width, length, radius)
            gap, limiting = min(
                (signed_gap(part, bound), obstacle)
                for part in sweep
                for obstacle, bound in fixed.items()
            )
            blocked = width > widths[gate]
            clear = width < widths[gate] and gap > 0
            if not (blocked or clear):
                raise ValueError(
                    f"No full sweep or compulsory cut for {name} via {branch}: {limiting}, {gap} mm."
                )
            routes[branch] = {
                "passes": clear,
                "gates": {n: widths[n] for n in gates},
                "gate": gate,
                "path": path,
                "minimum_sweep_gap_mm": gap,
                "limiting_obstacle": limiting,
            }
        reports[name] = {
            "width_mm": width,
            "length_mm": length,
            "radius_mm": radius,
            "obstacles": list(fixed.values()),
            "routes": routes,
        }

    outcomes = {}
    for variant, badges in layout["badges"].items():
        if set(badges) != {"yellow", "blue"} or set(badges.values()) != carts.keys():
            raise ValueError("Each badge must identify a distinct cart.")
        journeys = {badge: reports[name] for badge, name in badges.items()}
        outcomes[variant] = {
            "answer": "".join(
                letter
                for letter, (badge, branch) in OPTION_PAIRS.items()
                if journeys[badge]["routes"][branch]["passes"]
            ),
            "journeys": journeys,
        }
    return outcomes
