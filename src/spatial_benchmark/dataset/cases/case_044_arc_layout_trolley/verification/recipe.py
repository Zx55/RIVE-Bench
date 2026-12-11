"""Freeze the dressed trolley originals and emit Lean world and source judgments."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_044_arc_layout_trolley.layout import (
    CORE,
    QUERY,
    STATES,
    geometry,
    state_for,
)
from .measure import read_blobs
from .metrics import (
    GLOBAL_KEYS,
    LETTERS,
    PAIR_KEYS,
    check_witness,
    source_guard,
    world_values,
)

PREFIX = "arc_layout_trolley"


def geometry_receipt(layout: Record, rendered: Record) -> list[str]:
    if (
        layout != geometry()
        or rendered["authored_layout"] != layout
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("Wrong shared motion fixture or realism stage.")
    for capture in rendered["captures"]:
        role, state = state_for(capture["variant"], capture["view"])
        info = capture["findings"]
        node = layout["worlds"][state]
        if (
            info["role"] != role
            or info["state"] != state
            or not info["cpu_cycles"]
            or not info["reused_rigid_chassis"]
            or info["camera_type"] != ("PERSP" if role in (1, 3) else "ORTHO")
            or info["pairs"] != node["pairs"]
            or info["ball_supports"] != layout["ball_supports"]
        ):
            raise ValueError("Dressed capture contradicts the locked geometry.")
        for key, wheel in zip(("teal", "rust"), node["wheels"], strict=True):
            measured = info["wheels"][key]
            if (
                measured["contact"] != [*wheel["center"], 0]
                or measured["slope"] != wheel["slope"]
            ):
                raise ValueError("A fixed spindle or wheel footprint changed.")
            left, right = measured["axle_endpoints"]
            if (
                abs((right[1] - left[1]) / (right[0] - left[0]) - wheel["slope"]) > 1e-6
                or abs(left[2] - right[2]) > 1e-6
                or abs(left[2] - measured["tread_radius_m"]) > 1e-6
            ):
                raise ValueError(
                    "The photographed rigid bearings must share a horizontal axle."
                )
    a, b = (entry["center"] for entry in layout["worlds"]["base"]["wheels"])
    left, right = layout["ball_supports"]
    hull = (a, right, b, left)
    if not all(
        x * v - y * u > 0
        for (x, y), (u, v) in zip(hull, (*hull[1:], hull[0]), strict=True)
    ):
        raise ValueError(
            "The unloaded deck center must be inside the floor support polygon."
        )
    return [
        "Each captured trolley has one rigid chassis and two fixed horizontal spindle centerlines above their floor contact bands.",
        "The unloaded deck center is strictly inside the quadrilateral formed by the tire and ball-floor contacts.",
        "A finite green stripe spans the handle's X station while its Y center lies south of the handle.",
        "The lettered pin heads move with the deck. The separately lettered floor discs remain stationary.",
        "The two close inspection cameras register the spindle directions. Separate parallel plan crops register pin-to-disc positions on the same gridded floor.",
    ]


def labels(rendered: Record) -> dict[str, str]:
    return {
        variant: world_values(rendered["authored_layout"], state)["answer"]
        for variant, state in STATES.items()
    }


def source(root: Path, layout: Record, _rendered: Record) -> Record:
    readings = {}
    for variant, originals in original_images(root).items():
        if tuple(row["view"] for row in originals) != CORE:
            raise ValueError("Require all four calibrated source roles in order.")
        paths = {row["view"]: image_path(root, row["path"]) for row in originals}
        facts = read_blobs(paths, variant)
        guard = source_guard(facts)
        witness = world_values(layout, STATES[variant])
        check_witness(facts, witness)
        if guard["answer"] != witness["answer"]:
            raise ValueError(
                "Observed and built trolley states give different option predicates."
            )
        readings[variant] = facts | {"guard": guard}
    return {
        "readings": readings,
        "assumptions": [
            "The concrete contraction joints form one square court grid. Units are arbitrary up to a positive common scale. The same signed frame is registered by the floor studs, teal and rust bumper groups, and three asymmetrically spaced shared deck rivets.",
            "The projected spindle marks are points on one horizontal metal shaft centerline per bay. The visible tread midpoint gives the footprint below each shaft.",
            "Plan views are straight down with parallel projection. The visible pin and disc centers are directly above their planar positions.",
            "The small ball rollers impose no horizontal kinematic constraint. Each large fixed axle forbids a sideways wheel velocity, with both tires in floor contact.",
        ],
    }


def integer(value: int) -> str:
    return f"({value})" if value < 0 else str(value)


def val(x: int | list[int]) -> str:
    return integer(x) if isinstance(x, int) else f"⟨{integer(x[0])}, {integer(x[1])}⟩"


def body(fields: tuple[str, ...], values: Record) -> str:
    return "(fun " + " ".join(f"| .{key} => {val(values[key])}" for key in fields) + ")"


def pairs(values: Record) -> str:
    entries = ", ".join(body(PAIR_KEYS, values[letter]) for letter in LETTERS)
    return f"(fun i => #v[{entries}].get i)"


def world_term(w: Record) -> str:
    return f"⟨{w['scale']}, {body(GLOBAL_KEYS, w['globals'])}, {pairs(w['pairs'])}⟩"


def source_term(row: Record) -> str:
    return f"⟨{body(GLOBAL_KEYS, row['globals'])}, {pairs(row['pairs'])}⟩"


def guard_term(row: Record) -> str:
    return f"⟨{val(row['x_mm'])}, {val(row['y_mm'])}⟩"


def option(world: str, i: int, yes: bool) -> str:
    expr = f"{world}.closes {i}"
    return expr if yes else f"¬ {expr}"


def conjunction(items: list[str]) -> str:
    return " ∧ ".join(f"({value})" for value in items)


def verdicts(world: str, answer: str) -> list[str]:
    return [option(world, i, letter in answer) for i, letter in enumerate(LETTERS)]


def theorem(name: str, statement: str, proof: str) -> str:
    return f"theorem {name} : {statement} := by\n{proof}\n#print axioms {name}"


def source_witness(name: str, subject: str, bounds: str) -> str:
    return theorem(
        name,
        f"{subject}.satisfies {bounds}",
        (
            "  refine ⟨by decide, ?_, ?_⟩\n"
            "  · intro i; cases i <;> decide\n"
            "  · intro j i\n"
            "    have hj : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 := by omega\n"
            "    rcases hj with h | h | h | h <;> subst j <;> cases i <;> decide"
        ),
    )


def shortcut_proof(prefix: str, b: str, checks: Record) -> str:
    claims, facets, terms = [], [], []
    for i, letter in enumerate(LETTERS):
        positive = checks["disc_minus_pin_y_mm"][letter][0] > 0
        lemma = "strictlyPositive" if positive else "strictlyNegative"
        sign = f"0 < w.deltaY {i}" if positive else f"w.deltaY {i} < 0"
        claims.append(
            f"  have y{i} : {sign} := {lemma} hw.1 (hw.2.2 {i}) pairDeltaY (by decide)"
        )
    for method, solution in (
        ("imageDown", checks["image_down_answer"]),
        ("straightSouth", checks["straight_south_answer"]),
    ):
        for i, letter in enumerate(LETTERS):
            selector = f"w.{method} {i}"
            selected = letter in solution
            facets.append(selector if selected else f"¬ {selector}")
            terms.append(f"y{i}" if selected else f"Int.not_lt.mpr (Int.le_of_lt y{i})")

    return theorem(
        f"{prefix}_shortcuts",
        f"∀ w : World, w.satisfies {b} → " + conjunction(facets),
        "  intro w hw\n" + "\n".join(claims) + "\n  exact ⟨" + ", ".join(terms) + "⟩",
    )


def proofs(layout: Record, archived: dict[str, str], measured: Record) -> list[str]:
    lines = ["open ArcTrolley"]
    lines.extend(
        (
            "#print axioms ArcTrolley.centerOnAxles",
            "#print axioms ArcTrolley.handleMovesSouth",
            "#print axioms ArcTrolley.optionMeansNegativeDerivative",
        )
    )
    for variant, state in STATES.items():
        p = f"{PREFIX}_{variant}"
        w, b, g = f"{p}_world", f"{p}_bands", f"{p}_guard"
        row = measured["readings"][variant]
        lines.extend(
            (
                f"def {w} : World := {world_term(world_values(layout, state))}",
                f"def {b} : Source := {source_term(row)}",
                f"def {g} : Guard := {guard_term(row['guard'])}",
                theorem(
                    f"{p}_gt",
                    conjunction([f"{w}.valid", *verdicts(w, archived[variant])]),
                    "  decide",
                ),
                source_witness(f"{p}_exists", w, b),
                theorem(f"{p}_guard_checked", f"{g}.works {b}", "  decide"),
            )
        )
        clauses = ["(guardValid hw " + f"{p}_guard_checked).1"]
        for i, letter in enumerate(LETTERS):
            lemma = (
                "positiveOption" if letter in archived[variant] else "negativeOption"
            )
            clauses.append(f"{lemma} hw {p}_guard_checked {i} (by decide)")
        lines.append(
            theorem(
                f"{p}_source",
                f"∀ w : World, w.satisfies {b} → "
                + conjunction(["w.valid", *verdicts("w", archived[variant])]),
                "  intro w hw\n  exact ⟨" + ", ".join(clauses) + "⟩",
            )
        )

        lines.append(shortcut_proof(p, b, row["guard"]["shortcut_checks"]))

    for role in CORE:
        name = f"{PREFIX}_omit_{role}"
        values = world_values(layout, f"omit_{role}")
        w = f"{name}_world"
        lines.append(f"def {w} : World := {world_term(values)}")
        lines.append(
            theorem(
                f"{name}_possible",
                conjunction([f"{w}.valid", *verdicts(w, values["answer"])]),
                "  decide",
            )
        )
        lines.append(
            theorem(
                f"{name}_retains",
                f"Retains {role} {PREFIX}_base_world {w}",
                "  decide",
            )
        )
    return lines


def option_proofs(
    _options: dict[str, str], archived: dict[str, str], _measured: Record
) -> list[str]:
    lines = []
    for variant, answer in archived.items():
        prefix = f"{PREFIX}_{variant}"
        for i, letter in enumerate(LETTERS):
            predicate = option("w", i, letter in answer)
            lemma = "positiveOption" if letter in answer else "negativeOption"
            lines.append(
                theorem(
                    option_name(prefix, letter),
                    f"∀ w : World, w.satisfies {prefix}_bands → {predicate}",
                    f"  intro w hw\n  exact {lemma} hw {prefix}_guard_checked {i} (by decide)",
                )
            )
    return lines


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=source,
    proofs=proofs,
    check_geometry=geometry_receipt,
    labels=labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parent.parent / "lean",
    multiple_select=True,
)
