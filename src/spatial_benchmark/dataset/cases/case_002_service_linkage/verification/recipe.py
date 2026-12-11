"""Bind exact linkage constraints and four independent contact verdicts to one scene."""

from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_002_service_linkage.case import CASE
from spatial_benchmark.dataset.cases.case_002_service_linkage.layout import (
    EXPECTED,
    FILM,
    OPTIONS,
    PUCK_RADIUS,
    geometry as authored,
    world_name,
)
from spatial_benchmark.dataset.cases.case_002_service_linkage.verification.evidence import (
    source,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

SCALE = 100
CHOICES = tuple(sorted(OPTIONS))


def check_geometry(spec: Record, renderer: Record) -> list[str]:
    if spec != authored() or renderer["authored_layout"] != spec:
        raise ValueError("The evaluated scene and the configured metric world differ.")
    rows = {
        (row["variant"], row["view"]): row for row in renderer["captures_inspected"]
    }
    required = {(item.variant, item.view.id) for item in CASE.captures("dressed")}
    if set(rows) != required or len(rows) != len(renderer["captures_inspected"]):
        raise ValueError("Inconsistent bound capture pool.")
    for (variant, view), row in rows.items():
        role = view % 10
        key = world_name(variant, view)
        checks = row["findings"]
        assert checks["role"] == role and checks["world"] == key
        assert checks["projection"] == "ORTHO"
        assert checks["orthographic_width_m"] == FILM[role][3] / 1000
        assert checks["projected_witness_px"].keys() == checks["mesh_first_hits"].keys()
        if role in (3, 5):
            proof = checks["mechanics"]
            assert proof["stationary_bore_independent_motion"]
            assert proof["continuous_guide_wall_least_gap_mm"] >= 1
            assert proof["shoe_contact_level_mm"] == 795
            assert proof["detents_mm_relative_to_bore"] == [
                -80,
                spec["worlds"][key]["world"]["far_detent"],
            ]
            assert proof["installed"] == (role == 3)
        if role == 6:
            assert set(checks["occluded_witnesses"]) == set(CHOICES)
    return [
        "Both alternative linkage roots are behind the camera cover.",
        "The installed bore and the separated moving carrier share a fixed chart.",
        "The two visible detents agree with both physical travel stops.",
        "The shoe and witness puck faces meet on the same contact plane.",
        "The cassette lid hides all four resting pucks and fixed locator markers are still visible.",
    ]


def constructor(content: list[str | int]) -> str:
    return "⟨" + ", ".join(map(str, content)) + "⟩"


def band(x: Record) -> tuple[int, int]:
    return floor(x["lo"] * SCALE), ceil(x["hi"] * SCALE)


def bracket(value: float) -> tuple[int, int]:
    return floor(value * SCALE) - 1, ceil(value * SCALE) + 1


def by_choice(values: dict[str, str]) -> str:
    return (
        "(fun p => match p with "
        + " ".join(f"| .{letter.lower()} => {values[letter]}" for letter in CHOICES)
        + ")"
    )


def interval_rig(
    win: list[tuple[int, int]], pucks: dict[str, list[tuple[int, int]]]
) -> str:
    return constructor(
        [
            constructor([constructor(list(span)) for span in win]),
            by_choice(
                {
                    letter: constructor(
                        [constructor(list(span)) for span in pucks[letter]]
                    )
                    for letter in CHOICES
                }
            ),
        ]
    )


def actual_rig(record: Record, rectangle: str = "swept_rectangle_mm") -> str:
    rect = constructor([round(SCALE * v) for v in record[rectangle]])
    pucks = {
        p: constructor([round(SCALE * x), round(SCALE * y), SCALE * PUCK_RADIUS])
        for p, (x, y) in zip(OPTIONS, record["pucks_docked_mm"], strict=True)
    }
    return constructor([rect, by_choice(pucks)])


def exact_proofs(
    geometry: Record, _answers: dict[str, str], source_bounds: Record
) -> list[str]:
    output = ["open ServiceLinkage"]
    for key, world_data in geometry["worlds"].items():
        name = f"shoe_{key}"
        w = world_data["world"]
        x, y = world_data["selected_elbow_mm"]
        a, b = bracket(x)
        c, d = bracket(abs(y))
        prefix = f"{w['square_link']} {w['round_link']} {w['pin_span']} {SCALE}"
        output.extend(
            [
                f"def {name}_rig : Rig := {actual_rig(world_data)}",
                theorem(
                    f"{name}_link_x",
                    f"LinkXBracket {prefix} ⟨{a},{b}⟩",
                    "by unfold LinkXBracket; decide",
                ),
                theorem(
                    f"{name}_link_height",
                    f"LinkYBracket {prefix} ⟨{c},{d}⟩",
                    "by unfold LinkYBracket sq; decide",
                ),
                theorem(
                    f"{name}_wrong_side_blocked",
                    f"({15 * SCALE} : Int) < {a} ∧ {b} < {520 * SCALE} ∧ {160 * SCALE} < {c} ∧ {d} < {410 * SCALE}",
                ),
            ]
        )
        bounds = [bracket(edge) for edge in world_data["swept_rectangle_mm"]]
        puck_bounds = {
            p: [bracket(x), bracket(y), (PUCK_RADIUS * SCALE, PUCK_RADIUS * SCALE)]
            for p, (x, y) in zip(OPTIONS, world_data["pucks_docked_mm"], strict=True)
        }
        output.extend(
            emit_admission(
                f"{name}_world", f"{name}_rig", bounds, puck_bounds, EXPECTED[key]
            )
        )
        output.append(
            theorem(
                f"{name}_gt",
                string_picks(name, f"{name}_rig", EXPECTED[key]),
                f"{name}_world_source {name}_rig {name}_world_admitted",
            )
        )
    stress = source_bounds.get("stress")
    if stress is None:
        return output

    base = geometry["worlds"]["base"]
    puck_bounds = {
        letter: list(map(band, obs)) for letter, obs in stress["puck_mm"].items()
    }
    output.extend(
        emit_admission(
            "shoe_base_stress",
            "shoe_base_rig",
            list(map(band, stress["swept_mm"])),
            puck_bounds,
            EXPECTED["base"],
        )
    )
    for stop in ("home", "far"):
        rig = f"shoe_base_{stop}_rig"
        field = f"{stop}_rectangle_mm"
        output.append(f"def {rig} : Rig := {actual_rig(base, field)}")
        output.extend(
            emit_admission(
                f"shoe_base_{stop}_stress",
                rig,
                list(map(band, stress[field])),
                puck_bounds,
                "",
            )
        )
    return output


def string_picks(name: str, world: str, answer: str) -> str:
    terms = [
        f"Contact {world} .{p.lower()}"
        if p in answer
        else f"¬ Contact {world} .{p.lower()}"
        for p in CHOICES
    ]
    return " ∧ ".join(f"({term})" for term in terms)


def select_shift(lower: int, upper: int) -> int:
    if lower > upper:
        raise ValueError("The positive source band could leave the entire swept chart.")
    return min(max(0, lower), upper)


def emit_admission(
    prefix: str,
    rig: str,
    win: list[tuple[int, int]],
    pucks: dict[str, list[tuple[int, int]]],
    answers: str,
    *,
    unresolved: frozenset[str] = frozenset(),
) -> list[str]:
    ev = f"{prefix}_evidence"
    w = f"{prefix}_admitted"
    output = [
        f"def {ev} : Evidence := {interval_rig(win, pucks)}",
        theorem(
            w,
            f"Admissible {ev} {rig}",
            "by\n  unfold Admissible\n  constructor\n  · unfold OpeningEnclosed Encloses; decide\n  · intro p; cases p <;> (unfold DiskEnclosed Encloses; decide)",
        ),
    ]
    names = []
    for letter in CHOICES:
        if letter in unresolved:
            continue
        verdict = option_name(prefix, letter)
        cert = f"{verdict}_bounds"
        names.append(verdict)
        p = f".{letter.lower()}"
        if letter in answers:
            x, y, r = pucks[letter]
            dx = select_shift(win[0][1] - x[0], win[1][0] - x[1])
            dy = select_shift(win[2][1] - y[0], win[3][0] - y[1])
            if dx * dx + dy * dy > r[0] * r[0]:
                raise ValueError(f"{prefix}/{letter} cannot guarantee a hit.")
            output.append(
                theorem(
                    cert,
                    f"HitCert {ev} {p} ({dx}) ({dy})",
                    "by unfold HitCert sq; decide",
                )
            )
            statement = f"∀ world, Admissible {ev} world → Contact world {p}"
            body = f"fun _ h => soundHit h {cert}"
        else:
            output.append(
                theorem(cert, f"MissCert {ev} {p}", "by unfold MissCert; decide")
            )
            statement = f"∀ world, Admissible {ev} world → ¬ Contact world {p}"
            body = f"fun _ h => soundMiss h {cert}"
        output.append(theorem(verdict, statement, body))
    if not unresolved:
        output.append(
            theorem(
                f"{prefix}_source",
                f"∀ world, Admissible {ev} world → {string_picks(prefix, 'world', answers)}",
                "fun world h => " + constructor([f"{name} world h" for name in names]),
            )
        )
    return output


def source_option_proofs(
    _options: dict[str, str], answers: dict[str, str], observations: Record
) -> list[str]:
    output = []
    for key, checked in observations["measurements"].items():
        expected = EXPECTED[key]
        unresolved = frozenset(checked["unresolved_choices"])
        if set(checked["answer"]) != set(expected) - unresolved or (
            key in answers and (answers[key] != expected or unresolved)
        ):
            raise ValueError(f"World and original bounds differ for {key}.")
        win = list(map(band, checked["swept_mm"]))
        disks = {
            letter: list(map(band, obs)) for letter, obs in checked["puck_mm"].items()
        }
        output.extend(
            emit_admission(
                f"shoe_{key}",
                f"shoe_{key}_rig",
                win,
                disks,
                expected,
                unresolved=unresolved,
            )
        )
    return output


def labels(renderer: Record) -> dict[str, str]:
    return {
        variant: renderer["authored_layout"]["worlds"][variant]["answer"]
        for variant in VARIANTS
    }


RECIPE = Recipe(
    CASE.query,
    "shoe",
    source,
    exact_proofs,
    check_geometry,
    labels,
    option_proofs=source_option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
