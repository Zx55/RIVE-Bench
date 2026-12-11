"""Bind the shared lantern, measured elevation changes and source order proof."""

from itertools import product
from math import hypot
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import CAMERAS, CAPTURE_WORLDS, LABELS, LANTERN_LEVELS, OPTIONS, QUERY, Z0
from .measure import measure

PREFIX = "garden_walk_ascent"
ROLES = {1: "plan", 2: "first", 3: "second"}
SIDES = ("first", "second")


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["case_worlds"][variant]] for variant in VARIANTS}


def sequence(values: list[int]) -> list[int]:
    return [b - a for a, b in zip(values, values[1:])]


def total(bounds: dict[str, list[list[int]]], endpoint: int) -> int:
    return sum(max(0, run[endpoint]) for values in bounds.values() for run in values)


def check_geometry(layout: Record, world: Record) -> list[str]:
    if world["authored_layout"] != layout or world["case_worlds"] != CAPTURE_WORLDS:
        raise ValueError("Native grade and annotated layout records disagree.")
    reference = round(1_000_000 * Z0)
    for variant in VARIANTS:
        observed = world["evaluated_geometry"][variant]
        case_world = layout["worlds"][CAPTURE_WORLDS[variant]]
        for name in (
            "Shared level limestone junction",
            "Level gazebo terrace",
            "Walk starting forecourt",
        ):
            if abs(observed[name]["bounds_um"][2][1] - reference) > 2:
                raise ValueError(
                    "An approach, central landing, or terrace adds a hidden height change."
                )
        for i, h in enumerate(LANTERN_LEVELS):
            center = sum(observed[f"Landmark brass collar {i}"]["bounds_um"][2]) / 2
            if abs(center - h * 1_000_000) > 2:
                raise ValueError("The lantern's shared vertical scale moved.")
        for route in case_world["walks"].values():
            deck = observed[f"Terraced timber and stone path {route['edge']}"]
            sections = list(deck["treads_um"])
            y0 = 1000 * layout["joint_y_mm"]["first"][-1]
            y1 = 1000 * layout["joint_y_mm"]["second"][0]
            sections.append([y0, y1, reference, reference])
            sections.sort()
            if any(abs(a[1] - b[0]) > 1 for a, b in zip(sections, sections[1:])):
                raise ValueError("Successive physical treads do not connect.")
            if any(abs(tread[2] - tread[3]) > 1 for tread in sections):
                raise ValueError("An allegedly level tread is sloped.")
            heights = {y: h for y, _, h, _ in sections}
            joints = route["heights_mm"]
            for role, path in joints.items():
                indices = [position * 1000 for position in layout["joint_y_mm"][role]]
                if any(
                    abs(heights[y] - 1000 * h - reference) > 2
                    for y, h in zip(indices, path, strict=True)
                ):
                    raise ValueError(
                        "A rendered grade joint leaves its registered height."
                    )
                for a, b, d in zip(
                    indices[:-1], indices[1:], sequence(path), strict=True
                ):
                    actual = [z for y, z in heights.items() if a <= y <= b]
                    deltas = sequence(actual)
                    if d and any(v * d < 0 for v in deltas) or not d and any(deltas):
                        raise ValueError(
                            "An inspected run adds an unobserved intermediate rise."
                        )
            physical = sum(max(0, d) for d in sequence([x[2] for x in sections]))
            authored = 1000 * sum(
                max(0, d) for measured in joints.values() for d in sequence(measured)
            )
            if abs(physical - authored) > 6:
                raise ValueError(
                    "The sum over all real treads differs from the intended climb."
                )

            x_span = deck["bounds_um"][0]
            near_edge = x_span[1]
            eye, target, _, _ = CAMERAS["first"]
            horizontal, vertical = eye[0] - target[0], eye[2] - target[2]
            distance = hypot(horizontal, vertical)
            h, v = horizontal / distance, vertical / distance
            for key, state in observed.items():
                if not key.startswith("Clutter "):
                    continue
                px, py, pz = state["bounds_um"]
                if px[0] < x_span[1] and px[1] > x_span[0]:
                    raise ValueError("Garden dressing intrudes on a walk footprint.")
                photo_band = [h * z - v * x for z, x in product(pz, px)]
                for start, end, z, _ in sections:
                    if start < py[1] and end > py[0]:
                        edge = h * z - v * near_edge
                        if min(photo_band) - 3000 <= edge <= max(photo_band) + 3000:
                            raise ValueError(
                                "Garden dressing overlaps a measured fascia edge in the side photos."
                            )

    a, b = (CAMERAS[key] for key in SIDES)
    if a[0][::2] != b[0][::2] or a[1][::2] != b[1][::2] or a[2:] != b[2:]:
        raise ValueError("The companion profiles do not preserve the projection scale.")
    return [
        "All graded walks preserve the same forecourt, shared transition and gazebo terrace elevations.",
        "Every actual tread is level and consecutive changes within each grade run have one sign. Summing all positive changes equals the grade-joint ascent.",
        "The shared lantern collars retain both profile scales. The unrelated garden dressing clears all trail footprints and all measured fascia edges.",
    ]


def source(root: Path, layout: Record, world: Record) -> Record:
    observed = read_json(root / "private/observations.json")
    images = original_images(root)
    bindings = {(r["variant"], r["view"]): r["sha256"] for r in world["captures"]}
    result = {}
    for variant in VARIANTS:
        mark = observed[variant]
        state = layout["worlds"][CAPTURE_WORLDS[variant]]
        if [r["view"] for r in images[variant]] != list(ROLES):
            raise ValueError(
                "The selected images must contain the entrance and both elevation halves."
            )
        for row in images[variant]:
            index, digest = row["view"], row["sha256"]
            if (
                digest != mark["image_sha256"][str(index)]
                or digest != bindings[variant, index]
            ):
                raise ValueError(
                    "A marked grade or lantern belongs to a different photo."
                )
        colors = {
            path["edge"]: OPTIONS[letter] for letter, path in state["walks"].items()
        }
        if colors != mark["plan"]["names_by_color"]:
            raise ValueError("The entry signs disagree with the two profile frames.")
        bands = measure(mark)
        for letter, halves in bands.items():
            for side, changes in halves.items():
                actual = sequence(state["walks"][letter]["heights_mm"][side])
                if any(
                    not b[0] <= value <= b[1]
                    for b, value in zip(changes, actual, strict=True)
                ):
                    raise ValueError(
                        "The real graded run falls outside its marked source height change."
                    )
        bounds = {
            letter: [total(path, 0), total(path, 1)] for letter, path in bands.items()
        }
        winner = state["answer"]
        margins = {
            letter: bound[0] - bounds[winner][1]
            for letter, bound in bounds.items()
            if letter != winner
        }
        if min(margins.values()) <= 0:
            raise ValueError(
                "A rival's possible ascent still overlaps the winning path."
            )
        result[variant] = {
            "marks": mark,
            "bands": bands,
            "total_ascent_mm": bounds,
            "separation_mm": margins,
        }
    return result | {
        "model": "The orthographic profiles share the same pitch and horizontal reference. The two collars on the same landing lantern fix each relative vertical scale without using a camera's elevation. The grade breaks are the pale transverse joints viewed at the near-side painted fascia of each walk. Relative changes carry independent ±1.05-pixel endpoint errors and the lantern collars ±1.1 pixels. Each monotone grade run contributes its signed endpoint change if positive, and zero otherwise."
    }


def row(fields: list) -> str:
    return "⟨" + ", ".join(str(value) for value in fields) + "⟩"


def by_route(fields: list[str]) -> str:
    cases = [f"if k = {i} then {v} else" for i, v in enumerate(fields[:-1])]
    return "fun k => " + " ".join([*cases, fields[-1]])


def world_term(state: Record) -> str:
    return by_route(
        [
            row(
                [
                    row(sequence(state["walks"][letter]["heights_mm"][side]))
                    for side in SIDES
                ]
            )
            for letter in OPTIONS
        ]
    )


def observation_term(bands: Record) -> str:
    return by_route(
        [
            row([row([row(r) for r in bands[letter][side]]) for side in SIDES])
            for letter in OPTIONS
        ]
    )


def verdict(world: str, answer: str) -> str:
    a = tuple(OPTIONS).index(answer)
    return " ∧ ".join(f"less {world} {a} {i}" for i in range(4) if i != a)


def proof_text(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    output = ["open GardenWalkAscent"]
    for variant in VARIANTS:
        prefix = f"{PREFIX}_{variant}"
        w, obs = f"{prefix}_world", f"{prefix}_evidence"
        answer = answers[variant]
        output.append(
            f"def {w} : World := {world_term(layout['worlds'][CAPTURE_WORLDS[variant]])}"
        )
        output.append(
            f"def {obs} : Observation := {observation_term(evidence[variant]['bands'])}"
        )
        output.append(
            f"theorem {prefix}_gt : {verdict(w, answer)} := by decide\n#print axioms {prefix}_gt"
        )
        output.append(
            f"theorem {prefix}_observes : Admits {obs} {w} := by\n"
            "  unfold Admits FirstSeen LastSeen RunsSeen SpatialProofs.Interval.Contains\n"
            f"  decide\n#print axioms {prefix}_observes"
        )
        all_others = [letter for letter in OPTIONS if letter != answer]
        proven = []
        for letter in all_others:
            name = option_name(prefix, letter)
            a, b = (tuple(OPTIONS).index(k) for k in (answer, letter))
            output.append(
                f"theorem {name} (w : World) (seen : Admits {obs} w) : less w {a} {b} := by\n"
                f"  exact preferFromBounds seen (by decide)\n#print axioms {name}"
            )
            proven.append(f"{name} w seen")
        name = option_name(prefix, answer)
        output.append(
            f"theorem {name} (w : World) (seen : Admits {obs} w) : {verdict('w', answer)} := {row(proven)}\n"
            f"#print axioms {name}"
        )
        output.append(
            f"theorem {prefix}_source (w : World) (seen : Admits {obs} w) : {verdict('w', answer)} := {name} w seen\n"
            f"#print axioms {prefix}_source"
        )
    obs = f"{PREFIX}_base_evidence"
    for missing, retained in (
        ("first", "LastSeen"),
        ("second", "FirstSeen"),
        ("plan", "PhysicalRowsSeen"),
    ):
        stage = f"without_{missing}"
        w = f"{PREFIX}_{stage}"
        output.append(f"def {w} : World := {world_term(layout['worlds'][stage])}")
        name = f"{PREFIX}_omission_{missing}"
        output.append(
            f"theorem {name} : {retained} {obs} {w} ∧ {verdict(w, LABELS[stage])} := by\n"
            "  simp only [FirstSeen, LastSeen, PhysicalRowsSeen, RunsSeen, SpatialProofs.Interval.Contains]\n"
            f"  decide\n#print axioms {name}"
        )
    w = f"{PREFIX}_base_world"
    name = f"{PREFIX}_early_grade_trap"
    output.append(
        f"theorem {name} : ascent ({w} 0).first < ascent ({w} 3).first ∧ less {w} 3 0 := by decide\n"
        f"#print axioms {name}"
    )
    return output


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proof_text,
    check_geometry=check_geometry,
    labels=labels,
    lean_sources=Path(__file__).parents[1] / "lean",
)
