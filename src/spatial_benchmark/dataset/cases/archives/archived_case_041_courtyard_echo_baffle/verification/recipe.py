"""Photo-registered specular ray geometry and length comparisons."""

from collections.abc import Callable
from fractions import Fraction as Q
from itertools import product
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import (
    Band,
)
from spatial_benchmark.verification.evidence.optical.certificates import (
    check_layout,
    finite_verdict_lines,
    labels,
    theorem,
    with_bounds,
)
from spatial_benchmark.verification.evidence.optical.pixels import (
    axis_at,
    center,
    hue,
    rgb,
)
from spatial_benchmark.verification.evidence.optical.bounds import (
    greatest,
    least,
)
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.archives.archived_case_041_courtyard_echo_baffle.layout import (
    ANCHORS,
    QUERY,
)

PREFIX = "courtyard_echo"
UNIT = 1000


def point2d(samples: dict[str, tuple[Q, Q]], key: str, role: int) -> tuple[Band, Band]:
    origins, east, north = ANCHORS[role]
    a, b, c = (samples[k] for k in ("origin", "east", "north"))
    m = samples[key]
    if role != 1:
        return axis_at(m[0], a[0], b[0], origins[0], east[0], 2), axis_at(
            m[1], a[1], c[1], origins[1], north[1], 2
        )

    alternates = []
    determinants = set()
    for ax, ay, bx, by, cx, cy, mx, my in product(
        *[(p - 2, p + 2) for p in (*a, *b, *c, *m)]
    ):
        u = (bx - ax, by - ay)
        v = (cx - ax, cy - ay)
        p = (mx - ax, my - ay)
        det = u[0] * v[1] - u[1] * v[0]
        if not det:
            raise ValueError("The registered photo triangles can become collinear.")
        determinants.add(det > 0)
        alternates.append(
            (
                origins[0] + (east[0] - origins[0]) * (p[0] * v[1] - p[1] * v[0]) / det,
                origins[1]
                + (north[1] - origins[1]) * (u[0] * p[1] - u[1] * p[0]) / det,
            )
        )
    if len(determinants) != 1:
        raise ValueError("The registered image frame can reverse handedness.")
    xs, ys = zip(*alternates, strict=True)
    return Band(min(xs), max(xs)), Band(min(ys), max(ys))


def bounded(function: Callable[..., Q], *values: Band) -> Band:
    corners = [function(*corner) for corner in product(*[(v.lo, v.hi) for v in values])]
    return Band(min(corners), max(corners))


def source(root: Path, layout: Record, world: Record) -> Record:
    matches = {cap["sha256"]: cap["findings"] for cap in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        points = {}
        for item in photos:
            role = item["view"]
            hints = matches[item["sha256"]]["marks_px"]
            data = rgb(path / item["path"])
            names = {"origin": "amber", "east": "blue", "north": "teal"}
            if role == 1:
                names["clap"] = "rust"
            elif role == 2:
                names |= {"first": "rust", "last": "rust"}
            elif role == 3:
                names |= {"lower": "rust", "upper": "rust"}
            else:
                names |= dict(
                    zip(
                        "ABCDR",
                        ("teal", "rust", "purple", "amber", "cream"),
                        strict=True,
                    )
                )
            points[role] = {
                k: center(data, hints[k], (20, 20), hue(c)) for k, c in names.items()
            }
        x, y = point2d(points[1], "clap", 1)
        first = point2d(points[2], "first", 2)[0]
        last = point2d(points[2], "last", 2)[0]
        screen, lo = point2d(points[3], "lower", 3)
        extent = Q(75, 1000)
        screen = Band(screen.lo - extent, screen.hi + extent)
        _, hi = point2d(points[3], "upper", 3)
        receivers = {k: point2d(points[4], k, 4) for k in "ABCDR"}

        xr, yr = receivers["R"]
        margins = {}
        rational = {}
        for key, (xx, yy) in receivers.items():
            if (xx - x).lo <= 0:
                raise ValueError("The receiving survey must lie beyond the clap axis.")
            hit = bounded(lambda a, b, c, d: (a * d + c * b) / (d + b), x, y, xx, yy)
            cross = bounded(
                lambda a, b, c, d, e: (d * (e - a) + b * (e - c)) / (c - a),
                x,
                y,
                xx,
                yy,
                screen,
            )
            if key in "BCDR" and (screen - hit).lo <= 0:
                raise ValueError(
                    "A reflected segment starts at or beyond the absorber."
                )
            outside = greatest(lo - cross, cross - hi)
            if key == "R":
                if least(hit - first, last - hit, outside).lo <= 0:
                    raise ValueError(
                        f"The reference echo reaches {hit.values()} and crosses {cross.values()}, "
                        f"relative to floor absorber {lo.values()} through {hi.values()}. Clapper: {x.values()}, {y.values()}."
                    )
                continue
            distance_gap = (
                (xr - xx) * (xr + xx - x - x) + (yr - yy) * (yr + yy + y + y)
            ) / Band.around(10)
            margins[key] = least(hit - first, last - hit, outside, distance_gap)
            rational[key] = {"bounce_x": hit.values(), "screen_y": cross.values()}

        return {
            "registered_clapper": [x.values(), y.values()],
            "panel_span": [first.values(), last.values()],
            "absorber": [screen.values(), lo.values(), hi.values()],
            "paths": rational,
            "image_marker_pad_px": 2,
        }, margins

    return with_bounds(root, layout, world, read, UNIT)


def world_term(w: Record) -> str:
    x, y = (round(i * UNIT) for i in w["clap"])
    first, last = (round(i * UNIT) for i in w["panel"])
    screen, lo, hi = (round(i * UNIT) for i in w["absorber"])
    microphones = ", ".join(
        f"({round(a * UNIT)}, {round(b * UNIT)})" for a, b in w["receivers"]
    )
    return f"⟨{x}, {y}, {first}, {last}, {screen}, {lo}, {hi}, [{microphones}]⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    terms = ["open CourtyardEcho"]
    for name, w in layout["worlds"].items():
        term = f"{PREFIX}_{name}_world"
        terms.append(f"def {term} : Court := {world_term(w)}")
        if name != "base":
            terms.append(
                theorem(
                    f"{PREFIX}_control_{name}",
                    f"decisionSet {PREFIX}_base_world ≠ decisionSet {term}",
                )
            )
    return terms + finite_verdict_lines(PREFIX, "margin", answers, evidence)


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
