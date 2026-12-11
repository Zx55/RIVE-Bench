"""Bind photographed mineral identities and plane contours to the proof instance."""

from fractions import Fraction
from json import dumps, loads
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import (
    VARIANTS,
    image_path,
    original_images,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_057_ravine_marker_bed.geometry import (
    evaluate,
    receipt,
)
from spatial_benchmark.dataset.cases.case_057_ravine_marker_bed.layout import (
    CASE_ID,
    QUERY,
    geometry,
)
from spatial_benchmark.dataset.cases.case_057_ravine_marker_bed.model import (
    FACES,
    SPECIMEN,
)
from .measure import intersect, photo_measure

LETTERS = "ABCD"
STATES = {"base": "base", "twin": "03"}


def theorem(name: str, header: str, body: str) -> str:
    return f"theorem {name} {header} := by\n{body}\n#print axioms {name}\n"


def value(row: list | int | bool) -> str:
    if isinstance(row, bool):
        return str(row).lower()
    if isinstance(row, int):
        return f"({row})" if row < 0 else str(row)
    return "⟨" + ", ".join(value(r) for r in row) + "⟩"


def labels(world: Record) -> dict[str, str]:
    return {
        variant: evaluate(world["authored_layout"]["worlds"][key])["answer"]
        for variant, key in STATES.items()
    }


def geometry_check(config: Record, stage: Record) -> list[str]:
    if (
        config != geometry()
        or stage["authored_layout"] != config
        or stage["stage"] != "dressed"
    ):
        raise ValueError("The frozen geometry cannot be matched to its native render.")
    captures = stage["captures"]
    complete = {(state, role) for state in config["worlds"] for role in range(1, 6)}
    if len(captures) != 30 or {(e["state"], e["role"]) for e in captures} != complete:
        raise ValueError("The exact thirty-picture geometry pool is missing.")
    for row in captures:
        if not row["cpu_cycles"] or row["size_px"] != [1600, 1266]:
            raise ValueError("Unsupported native capture format.")
        if row["retained_groups"] != {str(row["role"]): True}:
            raise ValueError(
                "A shifted geometry group lacks a physical off-role occlusion certificate."
            )
        if set(row["hidden_whole_groups"]) != {
            str(i) for i in range(1, 6) if i != row["role"]
        }:
            raise ValueError("The capture omits an unaudited source group.")
    for state, w in config["worlds"].items():
        for key in ("lo", "hi"):
            intercept = 0.24 + w["axis_scale_z"] * w["bed"][key]
            for role, first, last, axis in (
                (1, -5.22, -0.47, "slope_x"),
                (2, 0.96, 6.01, "slope_y"),
            ):
                heights = [
                    intercept + w["axis_scale_z"] * w["bed"][axis] * x
                    for x in (first, last)
                ]
                # The extreme edge of the colored lamination stays inside the
                # textured cut-face plane rather than floating beyond its crest.
                if min(heights) - 0.2 < 0 or max(heights) + 0.2 > FACES[role][5] - 0.65:
                    raise ValueError(
                        f"Bed trace leaves its supporting rock {state} {key}"
                    )
        for letter, probes in w["probe_points"].items():
            for x, y, z in probes:
                if letter in "AB" and not (
                    y == -4.0 and 0.31 < x < 7.01 and 0 < z * 0.75 + 0.24 < 3.6
                ):
                    raise ValueError("A/B marker leaves the covered south face.")
                if letter in "CD" and not (
                    x == 5.7 and 0.55 < y < 6.93 and 0 < z * 0.75 + 0.24 < 6.47
                ):
                    raise ValueError("C/D marker leaves the covered east face.")
        height = 1.07 if w["selected_bed"] == "lo" else 2.28
        if not (0.0 < height < height + 0.52 < SPECIMEN[5] - 0.11):
            raise ValueError("The vein must stay on the same layered split rock.")
    receipt(config["worlds"]["base"])
    return [
        "The Y-zero and X-zero cuts are perpendicular vertical planes in the common signed quarry chart; they intersect each dark band in independent traces.",
        "Both bands and the separate same-site chipped specimen preserve the opposite order of the pale sage and rust laminae. Only the visually selected dark center plane is used in the marker judgment.",
        "The signed trace and covered marker faces stand on the same path level. Each marked course is half a metre high.",
        "All omitted-role changes are excluded from all other cameras by per-polygon frustum tests or by opaque cut-rock rectangles that visibly cover the intervening rays.",
    ]


def mm(row: list[float] | tuple[float, float]) -> list[int]:
    return [floor(1000 * row[0]), ceil(1000 * row[1])]


def closed_bands(photos: Record) -> Record:
    planes = {}
    sx = photos["01"]["trace_bounds"]
    sy = photos["02"]["trace_bounds"]
    for name in ("lo", "hi"):
        h = intersect([tuple(sx[name]["intercept_m"]), tuple(sy[name]["intercept_m"])])
        planes[name] = [mm(sx[name]["slope_per_m"]), mm(sy[name]["slope_per_m"]), mm(h)]
    marked = {}
    for role in ("04", "05"):
        for letter, pairs in photos[role]["marker_pairs"].items():
            marked[letter] = [[mm(b) for b in side["point_bounds_m"]] for side in pairs]
    return {"planes": planes, "selected": photos["03"]["selected"], "probes": marked}


def mul_exact(a: list[int], b: list[int]) -> list[int]:
    values = [p * q for p in a for q in b]
    return [min(values), max(values)]


def sub_exact(a: list[int], b: list[int]) -> list[int]:
    return [a[0] - b[1], a[1] - b[0]]


def height_guards(data: Record) -> Record:
    p, q, h = data["planes"][data["selected"]]
    out = {}
    for letter, probes in data["probes"].items():
        signs = []
        deltas = []
        for x, y, z in probes:
            vertical = mul_exact(sub_exact(z, h), [1000, 1000])
            lo, hi = sub_exact(sub_exact(vertical, mul_exact(p, x)), mul_exact(q, y))
            deltas.append([lo, hi])
            if lo > 0:
                signs.append(True)
            elif hi < 0:
                signs.append(False)
            else:
                raise ValueError(
                    f"The fitted whole-box sign crosses zero for {letter}."
                )
        out[letter] = {
            "above": signs,
            "signed_height_um": deltas,
            "crosses": signs[0] != signs[1],
        }
    return out


def source(root: Path, config: Record, stage: Record) -> Record:
    originals = original_images(root)
    links = loads((root / "private/native-to-neutral.json").read_text())
    marks = loads((Path(__file__).resolve().parent / "crop-marks.json").read_text())
    witness_charts = {(p["state"], p["role"]): p for p in stage["captures"]}
    evidence = {}
    for variant in VARIANTS:
        state = STATES[variant]
        images = {}
        if [x["view"] for x in originals[variant]] != list(range(1, 6)):
            raise ValueError("The canonical five original roles must remain in order.")
        for shot in originals[variant]:
            role = shot["view"]
            key = f"{role:02d}"
            raw = links[variant][key]
            native = witness_charts[(state, role)]
            if (
                raw["native_png_sha256"] != native["sha256"]
                or raw["neutral_png_sha256"] != shot["sha256"]
            ):
                raise ValueError(
                    "The photographed witness lost its raw-to-neutral provenance."
                )
            observed = photo_measure(
                image_path(root, shot["path"]), marks[f"{state}:{key}"], role
            )
            if observed["sha256"] != shot["sha256"]:
                raise ValueError("The fitted points do not bind the frozen originals.")
            images[key] = observed
        boxes = closed_bands(images)
        guard = height_guards(boxes)
        answer = "".join(k for k, v in guard.items() if v["crosses"])
        if answer != labels(stage)[variant]:
            raise ValueError("Guarded original read and native world disagree.")
        evidence[variant] = {
            "rgb_marked_observations": images,
            "source_bands_milli": boxes,
            "signed_height_guards": guard,
        }
    return loads(
        dumps(
            {
                "readings": evidence,
                "raw_to_neutral": links,
                "assumptions": [
                    "Face labels give the fixed X or Y coordinate, signed masonry stations give one along-face axis and the half-metre courses share one path elevation.",
                    "The dark layer center is the midpoint of its two photographed dark margins. Rust and sage in opposite order identify the physical layer on both cuts and on the oriented chipped rock.",
                    "All traces are ideal planar locally as stated in the question. The observed center is extended through the unexposed covered rock.",
                    "Fitted pixel uncertainty and conservative surface-relief corrections cover the independently measured face, trace and marker positions. Renderer camera poses serve only capture review and neighborhood location.",
                ],
            }
        )
    )


def exact(w: Record) -> Record:
    def fraction(a: float) -> Fraction:
        return Fraction(str(a))

    scale = 4
    size = fraction(w["axis_scale_z"])
    shift = fraction(w["raised_height_datum_m"])

    def scaled(v: Fraction) -> int:
        q = v * scale * 1000
        if q.denominator != 1:
            raise ValueError("Native layout is outside the exact rational world scale.")
        return q.numerator

    poles = w["bed"]
    slopes = [scaled(size * fraction(poles[k])) for k in ("slope_x", "slope_y")]
    planes = {
        key: slopes + [scaled(shift + size * fraction(poles[key]))]
        for key in ("lo", "hi")
    }
    points = {
        k: [
            [
                scaled(fraction(x)),
                scaled(fraction(y)),
                scaled(shift + size * fraction(z)),
            ]
            for x, y, z in pair
        ]
        for k, pair in w["probe_points"].items()
    }
    return {
        "scale": scale,
        "planes": planes,
        "selected": w["selected_bed"],
        "probes": points,
    }


def probes(rows: Record) -> str:
    return "\n".join(f"    | {i} => {value(rows[k])}" for i, k in enumerate(LETTERS))


def encode_world(name: str, w: Record) -> str:
    p = w["planes"]
    return f"""def {name} : Site where
  scale := {w["scale"]}
  lower := {value(p["lo"])}
  upper := {value(p["hi"])}
  selectUpper := {value(w["selected"] == "hi")}
  probes i := match i with
{probes(w["probes"])}
"""


def encode_source(name: str, b: Record) -> str:
    p = b["planes"]
    return f"""def {name} : Source where
  lower := {value(p["lo"])}
  upper := {value(p["hi"])}
  selectUpper := {value(b["selected"] == "hi")}
  probes i := match i with
{probes(b["probes"])}
"""


def predicate(w: str, index: int, accept: bool) -> str:
    p = f"Crossing {w} {index}"
    return p if accept else f"¬ ({p})"


def choose(sides: list[bool]) -> str:
    return {
        (False, True): "crossFromBelow",
        (True, False): "crossFromAbove",
        (False, False): "noCrossBelow",
        (True, True): "noCrossAbove",
    }[tuple(sides)]


def source_option_commands(answers: dict[str, str], observed: Record) -> list[str]:
    commands = []
    for variant, answer in answers.items():
        guards = observed["readings"][variant]["signed_height_guards"]
        for i, letter in enumerate(LETTERS):
            signs = guards[letter]["above"]
            a = "abovePlane" if signs[0] else "belowPlane"
            b = "abovePlane" if signs[1] else "belowPlane"
            name = option_name(f"{CASE_ID}_{variant}", letter)
            commands.append(
                theorem(
                    name,
                    f"(w : Site) (seen : w.fits {variant}Bands) : {predicate('w', i, letter in answer)}",
                    f"  exact {choose(signs)} ({a} seen (seen.2.2.2.2 {i}).1 (by decide))\n"
                    f"    ({b} seen (seen.2.2.2.2 {i}).2 (by decide))",
                )
            )
    return commands


def proofs(config: Record, answers: dict[str, str], observations: Record) -> list[str]:
    worlds = config["worlds"]
    cmds = ["open Ravine"]
    for key, w in worlds.items():
        name = "nominal" if key == "base" else f"change{key}"
        cmds.append(encode_world(name, exact(w)))
        if key != "base":
            cmds.append(
                theorem(
                    f"{name}_retains_other_observations",
                    f": Retains {int(key)} nominal {name}",
                    "  decide",
                )
            )
        rows = evaluate(w)["probes"]
        for i, letter in enumerate(LETTERS):
            row = rows[letter]
            sides = [d > 0 for d in row["signed_offset_m"]]
            method = choose(sides)
            cmds.append(
                theorem(
                    f"{name}_{letter.lower()}_option",
                    f": {predicate(name, i, row['crosses'])}",
                    f"  exact {method} (by decide) (by decide)",
                )
            )
    for variant, key in STATES.items():
        name = "nominal" if key == "base" else f"change{key}"
        evidence = observations["readings"][variant]
        cmds.append(encode_source(f"{variant}Bands", evidence["source_bands_milli"]))
        cmds.append(
            theorem(
                f"{CASE_ID}_{variant}_nonvacuous",
                f": {name}.fits {variant}Bands",
                "  decide",
            )
        )
        all_results = " ∧ ".join(
            predicate(name, i, letter in answers[variant])
            for i, letter in enumerate(LETTERS)
        )
        bodies = ", ".join(f"{name}_{letter.lower()}_option" for letter in LETTERS)
        cmds.append(
            theorem(
                f"{CASE_ID}_{variant}_gt", f": {all_results}", f"  exact ⟨{bodies}⟩"
            )
        )
    cmds += source_option_commands(answers, observations)
    for variant, answer in answers.items():
        all_results = " ∧ ".join(
            predicate("w", i, letter in answer) for i, letter in enumerate(LETTERS)
        )
        bodies = ", ".join(
            f"{CASE_ID}_{variant}_option_{letter.lower()} w seen" for letter in LETTERS
        )
        cmds.append(
            theorem(
                f"{CASE_ID}_{variant}_source",
                f"(w : Site) (seen : w.fits {variant}Bands) : {all_results}",
                f"  exact ⟨{bodies}⟩",
            )
        )
    return cmds


RECIPE = Recipe(
    query=QUERY,
    prefix=CASE_ID,
    source=source,
    proofs=proofs,
    check_geometry=geometry_check,
    labels=labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
