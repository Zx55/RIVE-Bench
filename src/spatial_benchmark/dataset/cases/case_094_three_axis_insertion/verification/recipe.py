"""Reconstruct registered tube segments and bound all three fitted guide phases."""

from itertools import pairwise
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_chart import (
    Point,
    displacement_bands,
    find_centers,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_094_three_axis_insertion.layout import (
    GRID_MM,
    PIPE_HALF,
    PROBE_HALF,
    QUERY,
    SOURCE,
    geometry,
    guide_points,
)

PREFIX = "tube_insertion"
LETTERS = "ABCD"
READ_ERROR_PX = 3.0
Band = list[int]
Triple = list[Band]


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if layout != geometry() or layout != rendered["authored_layout"]:
        raise ValueError("The evaluated tube differs from its component geometry.")
    for name, world in layout["states"].items():
        if any(
            sum(a != b for a, b in zip(p, q, strict=True)) != 1
            for p, q in pairwise(world["pipe"])
        ):
            raise ValueError(
                f"A welded segment leaves its claimed coordinate axis in {name}."
            )
        if not 0 < world["knee"] < world["drop"] or world["slide"] == 0:
            raise ValueError(f"The guide omits a distinct orthogonal stroke in {name}.")
        phases = guide_points(world["drop"], world["knee"], world["slide"])
        if any(
            sum(a != b for a, b in zip(p, q, strict=True)) != 1
            for p, q in pairwise(phases)
        ):
            raise ValueError(
                f"The fitted guide has an unproved diagonal stroke in {name}."
            )
    return [
        "Each joined tube component is axis-parallel and has a square section.",
        "Each guide phase is a fixed-attitude translation on exactly one world axis.",
        "One axis-parallel tube part and one axis-parallel translation sweep their Cartesian product. The guide sweeps the union of its three phases.",
        "The source observes upper stop, transfer and lower-stop geometry in one registered X–height frame. Each check cap has a fixed square volume.",
    ]


def relative(view: dict[str, Point], target: str, origin: str) -> list[list[int]]:
    x, y = view[target]
    ox, oy = view[origin]
    return displacement_bands(
        (x - ox, oy - y), view, 2 * GRID_MM, mark_error=READ_ERROR_PX
    )


def intersect(*bands: Band) -> Band:
    overlap = [max(b[0] for b in bands), min(b[1] for b in bands)]
    if overlap[0] > overlap[1]:
        raise ValueError("Registered observations have incompatible displacements.")
    return overlap


def negate(band: Band) -> Band:
    return [-band[1], -band[0]]


def guide_bands(
    guide: dict[str, Point], elevation: dict[str, Point]
) -> tuple[Band, Band, Band]:
    enter = relative(guide, "before_transfer", "upper")
    cross = relative(guide, "after_transfer", "before_transfer")
    leave = relative(guide, "lower", "after_transfer")
    terminal = relative(guide, "lower", "upper")
    if any(not axis[0] <= 0 <= axis[1] for axis in (enter[0], cross[1], leave[0])):
        raise ValueError("The source guide does not show the orthogonal strokes.")
    drop = intersect(
        negate(terminal[1]), relative(elevation, "stop_upper", "stop_lower")[1]
    )
    knee = intersect(
        negate(enter[1]), negate(relative(guide, "after_transfer", "upper")[1])
    )
    slide = intersect(cross[0], terminal[0])
    if not 0 < knee[0] <= knee[1] < drop[0] or slide[0] <= 0 <= slide[1]:
        raise ValueError(
            "The RGB guide leaves the transfer order or direction unresolved."
        )
    return drop, knee, slide


def axis_margin(a: Band, b: Band, probe: Band, u: Band, v: Band) -> Band:
    high = [max(a[i], b[i]) + max(u[i], v[i]) for i in range(2)]
    low = [min(a[i], b[i]) + min(u[i], v[i]) for i in range(2)]
    radius = PIPE_HALF + PROBE_HALF
    return [
        min(high[0] + radius - probe[1], probe[0] + radius - low[1]),
        min(high[1] + radius - probe[0], probe[1] + radius - low[0]),
    ]


def contact(
    first: Triple,
    second: Triple,
    probe: Triple,
    before: Triple,
    after: Triple,
) -> Band:
    margins = [
        axis_margin(a, b, p, u, v)
        for a, b, p, u, v in zip(first, second, probe, before, after, strict=True)
    ]
    return [min(row[i] for row in margins) for i in range(2)]


def largest(bands: list[Band]) -> Band:
    return [max(row[i] for row in bands) for i in range(2)]


def source(root: Path, layout: Record, rendered: Record) -> Record:
    indexed = {(r["variant"], r["view"]): r for r in rendered["captures"]}
    variants = {}
    for name, images in original_images(root).items():
        if [image["view"] for image in images] != list(SOURCE):
            raise ValueError(
                "The registered weld, probe, and guide photographs must keep their proof order."
            )
        raw = []
        for image in images:
            row = indexed[name, image["view"]]
            path = root / image["path"]
            if sha(path.read_bytes()) != row["sha256"] or row["projection"] != "ORTHO":
                raise ValueError(
                    "The measured welded frame must bind to its original RGB."
                )
            raw.append(find_centers(path, row["marks"], 17))
        front, side, plan, elev, guide = raw
        pipe = []
        for i in range(6):
            label = f"p{i}"
            x = relative(front, label, "p0")[0]
            y = relative(side, label, "p0")[0]
            za = relative(front, label, "z_origin")[1]
            zb = relative(side, label, "z_origin")[1]
            pipe.append([x, y, intersect(za, zb)])
        probes = [
            [*relative(plan, letter, "flange"), relative(elev, letter, "baseline")[1]]
            for letter in LETTERS
        ]
        drop, knee, slide = guide_bands(guide, elev)
        zero = [0, 0]
        poses = (
            [zero, zero, zero],
            [zero, zero, negate(knee)],
            [slide, zero, negate(knee)],
            [slide, zero, negate(drop)],
        )
        phases = list(pairwise(poses))
        phase_scores = [
            [
                largest([contact(a, b, p, u, v) for a, b in pairwise(pipe)])
                for u, v in phases
            ]
            for p in probes
        ]
        scores = [largest(phase) for phase in phase_scores]
        world = layout["states"][name]
        if any(
            not lo <= truth <= hi
            for truth, (lo, hi) in zip(world["margins"], scores, strict=True)
        ):
            raise ValueError(
                "RGB intervals fail to enclose the exact swept verdict margins."
            )
        variants[name] = {
            "scores": scores,
            "phase_scores_mm": phase_scores,
            "pipe_mm": pipe,
            "frames_mm": probes,
            "travel_mm": drop,
            "depth_to_transfer_mm": knee,
            "signed_transfer_mm": slide,
            "marks": [{k: list(v) for k, v in frame.items()} for frame in raw],
        }

    return {
        "variants": variants,
        "premises": "Distinct elbow collars and fixed guide planes register signed orthographic x, y and height coordinates. Rectangular pipe and frame profiles give half-widths 16 mm and 23 mm. Independent centroid errors of 3 px are expanded outward. Compare each test volume to the union of its three orthogonal stage sweeps.",
    }


def pack(value: list | int) -> str:
    if isinstance(value, int):
        return str(value)
    return "⟨" + ", ".join(pack(part) for part in value) + "⟩"


def truth(world: str, letter: str, answer: str) -> str:
    prop = f"outcome {world} .{letter.lower()}"
    return f"({prop})" if letter in answer else f"(¬ {prop})"


def proofs(layout: Record, _labels: dict[str, str], obs: Record) -> list[str]:
    lines = ["open TubeInsertion"]
    for name, model in layout["states"].items():
        prefix = f"{PREFIX}_{name}"
        world = prefix + "_world"
        lines.append(
            f"def {world} : World := {pack([*model['pipe'], model['drop'], model['knee'], model['slide'], *model['probes']])}"
        )
        answer = model["answer"]
        lines.append(
            theorem(
                prefix + "_gt", " ∧ ".join(truth(world, v, answer) for v in LETTERS)
            )
        )
        if name not in obs["variants"]:
            continue
        evidence = prefix + "_evidence"
        lines.append(
            f"def {evidence} : Evidence := {pack(obs['variants'][name]['scores'])}"
        )
        lines.append(theorem(prefix + "_compatible", f"Admits {evidence} {world}"))
        lines.append(
            theorem(
                prefix + "_inhabited",
                f"∃ w, Admits {evidence} w",
                f"⟨{world}, {prefix}_compatible⟩",
            )
        )
        terms = []
        for letter in LETTERS:
            alias = option_name(prefix, letter)
            steps = f"by\n  intro w h\n  simp [outcome, center]\n  simp [Admits, TubeInsertion.Contains, {evidence}] at h\n  omega"
            lines.append(
                theorem(
                    alias,
                    f"∀ w, Admits {evidence} w → {truth('w', letter, answer)}",
                    steps,
                )
            )
            terms.append(f"{alias} w h")
        lines.append(
            theorem(
                prefix + "_source",
                f"∀ w, Admits {evidence} w → "
                + " ∧ ".join(truth("w", y, answer) for y in LETTERS),
                "fun w h => ⟨" + ", ".join(terms) + "⟩",
            )
        )
    return lines


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).parents[1] / "lean",
    multiple_select=True,
)
