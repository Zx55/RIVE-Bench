"""Independent image-backed interval certificate."""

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
    center,
    hue,
    rgb,
)
from spatial_benchmark.verification.evidence.optical.bounds import (
    least,
)
from spatial_benchmark.verification.recipe import Recipe
from spatial_benchmark.dataset.cases.case_089_oblique_timed_shutters.layout import QUERY

PREFIX = "oblique_timed_shutters"
UNIT = 1000


COLORS = ("teal", "rust", "purple", "amber")


def source(root: Path, layout: Record, world: Record) -> Record:
    matches = {cap["sha256"]: cap["findings"] for cap in world["captures"]}

    def read(
        path: Path, photos: list[Record], scene: Record
    ) -> tuple[Record, dict[str, Band]]:
        chart = {}
        frames = set()
        for photo in photos:
            role = photo["view"]
            picture = rgb(path / photo["path"])
            hints = matches[photo["sha256"]]["marks_px"]
            names = {"lo": "blue", "hi": "amber"}
            if role == 1:
                names |= {"lamp": "rust", "one": "teal", "two": "rust"} | dict(
                    zip("ABCD", COLORS, strict=True)
                )
            elif role in (2, 3):
                names |= {
                    "a-begin": "teal",
                    "a-end": "teal",
                    "b-begin": "rust",
                    "b-end": "rust",
                    "carrier": "teal",
                }
            else:
                names["stop"] = "teal"
            pts = {
                k: center(picture, hints[k], (15, 15), hue(c)) for k, c in names.items()
            }
            frames.add((tuple(pts["lo"]), tuple(pts["hi"])))
            chart[role] = {
                k: (Band.around(x, 2), Band.around(-y, 2))
                for k, (x, y) in pts.items()
                if k not in {"lo", "hi"}
            }
        if len(frames) != 1:
            raise ValueError(
                "Shutter witnesses do not share the square-on physical registration."
            )
        lamp_x, lamp_y = chart[1]["lamp"]
        start, later = chart[2], chart[3]

        def shift(shutter: str) -> Band:
            names = [f"{shutter}-{edge}" for edge in ("begin", "end")]
            if shutter == "a":
                names.append("carrier")
            bands = [later[k][1] - start[k][1] for k in names]
            band = Band(
                max(bound.lo for bound in bands), min(bound.hi for bound in bands)
            )
            if band.lo > band.hi:
                raise ValueError(
                    "The observed shutter endpoints disagree with rigid translation."
                )
            return band

        def project(x: Band, y: Band, screen: Band) -> Band:
            # Include the whole shutter thickness in the shared pixel basis.
            t = screen + Band.around(0, 9)
            corners = product(*[(v.lo, v.hi) for v in (x, y, lamp_x, lamp_y, t)])
            crossings = [
                ly + (ty - ly) * (sx - lx) / (tx - lx) for tx, ty, lx, ly, sx in corners
            ]
            return Band(min(crossings), max(crossings))

        forward, back = shift("a"), shift("b")
        if forward.lo <= 0 or back.hi >= 0:
            raise ValueError("The observed shutter directions are unresolved.")
        travel = chart[4]["stop"][1] - start["carrier"][1]
        stop = travel / forward
        margins, rays = {}, {}
        for key in "ABCD":
            x, y = chart[1][key]
            qa, qb = (project(x, y, chart[1][k][0]) for k in ("one", "two"))
            a_in = (qa - start["a-end"][1]) / forward
            a_out = (qa - start["a-begin"][1]) / forward
            b_in = (qb - start["b-begin"][1]) / back
            b_out = (qb - start["b-end"][1]) / back
            margins[key] = least(
                a_out - a_in,
                a_out - b_in,
                a_out,
                b_out - a_in,
                b_out - b_in,
                b_out,
                (travel - qa + start["a-end"][1]) / forward,
                stop - b_in,
                stop,
            )
            rays[key] = [qa.values(), qb.values()]
        return {
            "rates": [forward.values(), back.values()],
            "stop": stop.values(),
            "ray_crossings": rays,
            "marker_pad_px": 2,
        }, margins

    return with_bounds(root, layout, world, read, UNIT)


def world_term(w: Record) -> str:
    targets = ", ".join(str(round(x * UNIT)) for x in w["targets"])
    initial, stop, fwd, back = (
        round(x * UNIT) for x in (w["initial"], w["stop"], *w["speed"])
    )
    return f"⟨[{targets}], {initial}, {stop}, {fwd}, {back}⟩"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open ObliqueTimedShutters"]
    for name, world in layout["worlds"].items():
        term = f"{PREFIX}_{name}_world"
        lines.append(f"def {term} : Survey := {world_term(world)}")
        if name != "base":
            lines.append(
                theorem(
                    f"{PREFIX}_control_{name}",
                    f"decisionSet {PREFIX}_base_world ≠ decisionSet {term}",
                )
            )
    return lines + finite_verdict_lines(PREFIX, "margin", answers, evidence)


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
