"""Verify the continuation deck and the two complete competing path lengths."""

import math
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    OPTIONS,
    POSITION_BOUND_MM,
    PRIVATE,
    QUERY,
    STATES,
    geometry,
    role_for,
)
from .rgb import source
from .topology import verify_paths

PREFIX = "arcadewalk"
LETTERS = "ABCD"
RIM = f"{PREFIX}_rim"


def fields(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def ints(parts: list[int]) -> str:
    return fields(list(map(str, parts)))


def key(value: str) -> str:
    return "." + value.lower()


def bool_term(value: bool | int) -> str:
    return "true" if value else "false"


def stem(name: str) -> str:
    return PREFIX + "_" + name.replace("-", "_")


def leg_offsets(positions: list[list[int]]) -> list[tuple[int, int]]:
    return [
        (abs(ax - bx), abs(ay - by))
        for (ax, ay), (bx, by) in zip(positions[:-1], positions[1:], strict=True)
    ]


def exact_legs(route: Record) -> list[list[int]]:
    return [
        [x, y, math.isqrt(x * x + y * y)] for x, y in leg_offsets(route["vertices_mm"])
    ]


def measured_legs(route: Record) -> list[list[int]]:
    note = []
    wiggle = 2 * POSITION_BOUND_MM
    for dx, dy in leg_offsets(route["vertices_mm"]):
        lx, hx = max(0, dx - wiggle), dx + wiggle
        ly, hy = max(0, dy - wiggle), dy + wiggle
        lo = math.isqrt(lx * lx + ly * ly)
        hi = math.isqrt(hx * hx + hy * hy) + 1
        note.append([lx, hx, ly, hy, lo, hi])
    return note


def table(name: str, row: Record, bounds: bool) -> str:
    type_name = "LegBox" if bounds else "Leg"
    measured = measured_legs if bounds else exact_legs
    rows = []
    for k in LETTERS:
        term = "[" + ", ".join(ints(leg) for leg in measured(row["paths"][k])) + "]"
        rows.append(f"  | {key(k)} => {term}")
    return f"def {name} : Mark → List {type_name}\n" + "\n".join(rows)


def allowable(photo: Record, name: str) -> bool:
    return photo["in_frame"] and (photo["object"] or "").startswith(name)


def check_geometry(layout: Record, native: Record) -> list[str]:
    if (
        layout != geometry()
        or layout != native["authored_layout"]
        or native["stage"] != "dressed"
    ):
        raise ValueError("The recorded arcade and the evaluated geometry differ.")
    all_worlds = layout["states"] | layout["controls"]
    for row in all_worlds.values():
        verify_paths(row["paths"])
    photos = {(row["variant"], row["view"]): row for row in native["captures"]}
    expected = {(category, role) for category in STATES for role in (1, 2, 3, 4)}
    expected |= {("base", v) for v in PRIVATE}
    if set(photos) != expected or len(photos) != len(native["captures"]):
        raise ValueError("A front, exit, or shortest-route control is missing.")
    for (category, index), photo in photos.items():
        role, mode = role_for(category, index)
        kind = "ORTHO" if role == 3 else "PERSP"
        if (photo["role"], photo["state"], photo["device"], photo["camera_type"]) != (
            role,
            mode,
            "CPU",
            kind,
        ):
            raise ValueError(
                "The certified arcade originals use a different camera or scene."
            )
        if role == 1 and not allowable(photo["active_stripe"], "Doorway stripe"):
            raise ValueError("The entrance stripe is hidden in the source.")
        if role in (2, 3):
            for v in photo["landings"]:
                if not allowable(v["center"], "Stationary arcade") or not all(
                    allowable(mark, "Stationary arcade") for mark in v["cap_rays"]
                ):
                    raise ValueError("The two matching landing patterns are obscured.")
        if role == 2:
            high = 1 - photo["low_landing"]
            active = photo["mid_stair_candidates"][high]
            rival = photo["mid_stair_candidates"][1 - high]
            if not allowable(active, "Rear staircase") or allowable(
                rival, "Rear staircase"
            ):
                raise ValueError(
                    "The upper-flight and low-deck heights are not distinct in the reverse view."
                )
        if role == 3:
            cfg = all_worlds[category if index not in PRIVATE else mode]
            if not allowable(photo["fountain"], "Round fountain threshold"):
                raise ValueError("The common fountain center is missing.")
            for mark, route in photo["routes"].items():
                coords = cfg["paths"][mark]["vertices_mm"]
                nominal = sum(
                    math.dist(a, b)
                    for a, b in zip(coords[:-1], coords[1:], strict=True)
                )
                if abs(nominal - route["length_m"] * 1000) > 0.002:
                    raise ValueError(
                        "The surveyed centerline length differs from its in-world path."
                    )
                if not allowable(
                    route["rim_check"], "Round fountain threshold"
                ) or not all(
                    allowable(p, "Marked brick walks") for p in route["center_samples"]
                ):
                    raise ValueError(
                        "A marked passage misses the intended fountain boundary."
                    )
    return [
        "The stripe is visible on the originating deck. The high flight's stair noses and the two different landing paver patterns identify its exit in the reversed view.",
        "The 1,000 mm square plaza paving scales the full centerlines. Each path section is visible and readable in the native plan.",
        "The four paths only share their intended branch and fountain endpoints. All final rays stop at the same 1,180 mm radius, with up to 3 mm of polygonal edge tolerance.",
        "The proof sums every section, with 20 mm of uncertainty in each coordinate of the visible points and up to a millimeter of length rounding for every leg.",
    ]


def labels(world: Record) -> dict[str, str]:
    return {
        name: entry["answer"]
        for name, entry in world["authored_layout"]["states"].items()
    }


def world_proofs(layout: Record, answers: dict[str, str], _source: Record) -> list[str]:
    proof = [
        "open ArcadeFountain",
        f"def {RIM} : Int := {layout['rim_radius_mm']}",
        theorem(
            PREFIX + "_common_rim",
            f"∀ s t : Int, s - {RIM} < t - {RIM} ↔ s < t",
            f"fun s t => commonCutback s t {RIM}",
        ),
    ]
    for name, row in (layout["states"] | layout["controls"]).items():
        stem_name = stem(name)
        world = stem_name + "_world"
        proof.append(table(stem_name + "_legs", row, False))
        proof.append(
            f"def {world} : World := "
            + fields(
                [
                    bool_term(row["stripe_high"]),
                    bool_term(row["low_landing"]),
                    stem_name + "_legs",
                    RIM,
                ]
            )
        )
        if name in answers and answers[name] != row["answer"]:
            raise ValueError("The scored walk disagrees with the native geometry.")
        claims = [
            f"(shortest {world} {key(k)})"
            if k == row["answer"]
            else f"(¬ shortest {world} {key(k)})"
            for k in LETTERS
        ]
        proof.append(theorem(stem_name + "_gt", " ∧ ".join(claims)))
    base = stem("base") + "_world"
    for ix, alternate, held, choose in (
        (1, "changed-stripe", ("lowerExitEast", "legs"), "C"),
        (2, "changed-junction", ("stripeHigh", "legs"), "C"),
        (3, "twin", ("stripeHigh", "lowerExitEast"), "B"),
    ):
        staged = stem(alternate) + "_world"
        shared = [f"{base}.{keep} = {staged}.{keep}" for keep in held]
        outcome = [
            f"shortest {base} .a",
            f"¬ shortest {staged} .a",
            f"shortest {staged} {key(choose)}",
        ]
        proof.append(
            theorem(
                f"{PREFIX}_omit{ix}",
                " ∧ ".join(shared + outcome),
                "⟨rfl, rfl, by decide, by decide, by decide⟩",
            )
        )
    return proof


def source_proofs(
    options: dict[str, str], answers: dict[str, str], read: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The comparison choices use a different set of bench colors.")
    output = []
    for name, shape in read["variants"].items():
        pfx = stem(name)
        evidence = pfx + "_evidence"
        world = pfx + "_world"
        output.append(table(pfx + "_observed", shape, True))
        output.append(
            f"def {evidence} : Evidence := "
            + fields(
                [
                    bool_term(shape["stripe_high"]),
                    bool_term(shape["low_landing"]),
                    pfx + "_observed",
                ]
            )
        )
        output.append(
            theorem(
                pfx + "_compatible",
                f"Admits {evidence} {world}",
                "by\n  refine ⟨rfl, rfl, ?_⟩\n  intro choice; cases choice <;> decide",
            )
        )
        output.append(
            theorem(
                pfx + "_inhabited",
                f"∃ w, Admits {evidence} w",
                fields([world, pfx + "_compatible"]),
            )
        )
        is_east = shape["stripe_high"] ^ bool(shape["low_landing"])
        clauses, methods = [], []
        for k in LETTERS:
            lookup = option_name(pfx, k)
            result = f"shortest w {key(k)}"
            eligible = (k in "CD") == is_east
            yes = k == answers[name]
            if yes:
                method = "best"
                arg = "(by decide) (by decide)"
            elif eligible:
                method = "slower"
                arg = "(by decide)"
            else:
                method = "wrongLanding"
                arg = "(by decide)"
            claim = f"({result})" if yes else f"(¬ {result})"
            output.append(
                theorem(
                    lookup,
                    f"∀ w, Admits {evidence} w → {claim}",
                    f"fun w h => {method} {evidence} w {key(k)} h {arg}",
                )
            )
            clauses.append(claim)
            methods.append(f"{lookup} w h")
        output.append(
            theorem(
                pfx + "_source",
                f"∀ w, Admits {evidence} w → " + " ∧ ".join(clauses),
                "fun w h => " + fields(methods),
            )
        )
    return output


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    world_proofs,
    check_geometry,
    labels,
    option_proofs=source_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
