"""Bind the exact stone-pier geometry and measured originals to Lean."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_049_pier_surface_tape.geometry import compute
from spatial_benchmark.dataset.cases.case_049_pier_surface_tape.layout import (
    ADDITIONAL_STATES,
    CORE,
    OPTIONS,
    QUERY,
    SOURCE_STATES,
    UNIT,
    alteration,
    geometry,
    state_for,
)

from .bounds import SCALE, certificate, exact, exact_certificate, measured
from .rgb import read_packet

PREFIX = "pier_tape"
STATES = SOURCE_STATES | {state: state for state in ADDITIONAL_STATES}


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if (
        rendered["authored_layout"] != layout
        or layout != geometry()
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("Rendered layout does not match the authored plan.")
    available = set()
    for row in rendered["captures"]:
        item = row["findings"]
        role, state = state_for(row["variant"], row["view"])
        available.add((role, state))
        if (item["role"], item["state"], item["device"], item["camera_type"]) != (
            role,
            state,
            "CPU",
            "ORTHO",
        ):
            raise ValueError("A camera role, alternate world, or CPU setting is wrong.")
        g, tiles = exact(state)
        parts = item["parts"]
        actual = [
            parts["width"],
            parts["depth"],
            parts["height"],
            parts["blue"][0],
            parts["blue"][2],
            parts["red"][0],
            parts["red"][2],
        ]
        if any(
            abs(x * v - y) > 0.0001
            for x, y, v in zip(actual, g, (SCALE,) * 7, strict=True)
        ):
            raise ValueError(
                "The actual dimensions and survey studs disagree with the exact model."
            )
        if parts["blue"][1] != 0 or parts["red"][1] != parts["depth"]:
            raise ValueError("The survey studs must lie on opposed facades.")
        if parts["key_y"] != [0, parts["depth"]] or parts["coat_m"] > 0.00012:
            raise ValueError("The keyed corners or thin face coatings changed.")
        if parts["patches"] != {
            k: [x / SCALE for x in vals] for k, vals in tiles.items()
        }:
            raise ValueError("The exposed inlays disagree with the world geometry.")
        if any(
            abs(x - g[j] * UNIT / SCALE) > 0.000005
            for j, x in enumerate(parts["body_m"])
        ):
            raise ValueError(
                "The evaluated stone mesh is not the stated rectangular solid."
            )
    if available != {(role, state) for state in STATES.values() for role in CORE}:
        raise ValueError(
            "Each of the six worlds needs five calibrated render captures."
        )
    return [
        "The body has sharp rectangular edges and a flat crest. Rulers, studs, and lettered inlays have no more than 0.12 mm of surface relief.",
        "The blue and red centers have matching front and rear width axes after matching the square and round corner repair keys on the short face.",
        "The nine exact face developments were independently recomputed from box face vertices. The direct left, right and crest chords are realized by endpoint-interior strips.",
    ]


def archived(world: Record) -> dict[str, str]:
    if world["authored_layout"] != geometry():
        raise ValueError("Archived geometry changed.")
    return {
        name: compute(alteration(state))["answer"]
        for name, state in SOURCE_STATES.items()
    }


def check_reading(state: str, reading: Record, views: dict[int, Record]) -> Record:
    g, tiles = measured(reading)
    values, rectangles = exact(state)
    for band, x in zip(g, values, strict=True):
        if not band.lo <= x <= band.hi:
            raise ValueError(
                f"The independent source interval {band} misses evaluated value {x}."
            )
    for key, vals in rectangles.items():
        for band, x in zip(tiles[key], vals, strict=True):
            if not band.lo <= x <= band.hi:
                raise ValueError(
                    f"A source edge interval misses evaluated {key} edge {x}."
                )
    # Registration is decoded from the source and then checked against the camera
    # projection, which does not enter the source intervals.
    for role, kind in ((1, "blue"), (2, "red")):
        pixels = reading["studs"][kind]["pixel"]
        if (
            max(
                abs(a - b)
                for a, b in zip(pixels, views[role]["marks"][kind], strict=True)
            )
            > 2
        ):
            raise ValueError(
                "The recovered stud center misses the evaluated projection."
            )
    if abs(reading["crest"]["pixel_y"] - views[3]["marks"]["face_rectangle"][1][1]) > 2:
        raise ValueError("The measured top boundary misses the evaluated projection.")
    return reading | {
        "proof": certificate(state, g, tiles),
        "answer": compute(alteration(state))["answer"],
    }


def source(root: Path, _layout: Record, world: Record) -> Record:
    observations = {}
    originals = original_images(root)
    extra = root / "private/control-originals"
    for identity, state in STATES.items():
        if identity not in originals and not extra.is_dir():
            continue
        captures = {
            row["findings"]["role"]: row
            for row in world["captures"]
            if row["findings"]["state"] == state
        }
        if identity in originals:
            if [image["view"] for image in originals[identity]] != list(CORE):
                raise ValueError("Read the five original crops in role order.")
            paths = {
                image["view"]: image_path(root, image["path"])
                for image in originals[identity]
            }
        else:
            paths = {i: extra / state / f"{i:02}.png" for i in CORE}
        if any(
            sha(path.read_bytes()) != captures[i]["sha256"] for i, path in paths.items()
        ):
            raise ValueError("An original does not match its rendered world.")
        observations[identity] = check_reading(
            state,
            read_packet(paths, state),
            {i: row["findings"] for i, row in captures.items()},
        )
    return {
        "sources": observations,
        "scope": "All positive-scale coordinates in the independently measured intervals, on the stated exposed rectangular shell.",
    }


def product(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def indexed(parts: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(parts) + "].get i)"


def record(g: list[str], t: list[str], scale: str | None = None) -> str:
    return product([*([] if scale is None else [scale]), indexed(g), indexed(t)])


def int_pair(p: list[int]) -> str:
    return product(list(map(str, p)))


def split_fin(count: int, omit_idx: int = -1) -> str:
    split = " ∨ ".join(f"i.val = {k}" for k in range(count))
    names = "|".join("h" for _ in range(count))
    head = [f"have cases : {split} := by omega", f"rcases cases with {names}"]
    branches = []
    for k in range(count):
        branches.extend(
            [
                f"· have hi : i = {k} := Fin.ext h",
                "  subst i",
                "  exact False.elim (different rfl)" if k == omit_idx else "  decide",
            ]
        )
    return "\n".join("  " + line for line in [*head, *branches])


def least(name: str, e: str, proof: Record) -> str:
    r = proof["winner"]
    tactic = "by\n  intro i different\n" + split_fin(9, r)
    return theorem(name, f"Least {e} {r}", tactic)


def admissions(name: str, e: str, w: str) -> str:
    geom = split_fin(7).replace("\n", "\n  ")
    tiles = split_fin(4).replace("\n", "\n  ")
    tactic = f"by\n  refine ⟨by decide, ?_, ?_⟩\n  · intro i\n  {geom}\n  · intro i\n  {tiles}"
    return theorem(name, f"Admits {e} {w}", tactic)


def conditions(stem: str, proof: Record) -> list[str]:
    e = f"{stem}_evidence"
    g = [int_pair(b) for b in proof["geometry_bands"]]
    tiles = [product([int_pair(b) for b in proof["tile_bands"][k]]) for k in OPTIONS]
    return [
        f"def {e} : Evidence := {record(g, tiles)}",
        least(f"{stem}_least", e, proof),
    ]


def verdicts(stem: str, w: str, proof: Record, *, general: bool) -> list[str]:
    r = proof["winner"]
    e = f"{stem}_evidence"
    h = "h" if general else f"{stem}_compatible"
    quantifier = f"∀ w, Admits {e} w → " if general else ""
    output, goals, members = [], [], []
    for i, key in enumerate(OPTIONS):
        choice = proof["options"][key]
        flag = choice["crosses"]
        statement = ("" if flag else "¬ ") + f"answer {w} {i}"
        result = option_name(stem, key)
        if flag:
            n, d = choice["t"]
            witness = f"optionTrue {h} (by decide) {stem}_least (by decide : Interior {e} {r} {i} {n} {d})"
        else:
            witness = f"optionFalse {h} {stem}_least (by decide : Outside {e} {r} {i})"
        output.append(
            theorem(
                result,
                quantifier + statement,
                ("fun w h => " if general else "") + witness,
            )
        )
        goals.append(f"({statement})")
        members.append(f"{result} w h" if general else result)
    method = "fun w h => " if general else ""
    name = f"{stem}_source" if general else f"{stem.removesuffix('_exact')}_gt"
    output.append(
        theorem(name, quantifier + " ∧ ".join(goals), method + product(members))
    )
    return output


def emit_world(layout: Record, labels: dict[str, str], _reading: Record) -> list[str]:
    if layout != geometry():
        raise ValueError("The emitted exact terms require the evaluated layout.")
    out = [
        "open PierTape",
        "set_option maxHeartbeats 5000000",
        "#print axioms PierTape.geometryDominates",
        "#print axioms PierTape.crossesWith",
        "#print axioms PierTape.avoidsWith",
    ]
    for identity, state in STATES.items():
        stem = f"{PREFIX}_{identity}"
        w = f"{stem}_world"
        g, tiles = exact(state)
        out.append(
            f"def {w} : World := {record(list(map(str, g)), [int_pair(tiles[k]) for k in OPTIONS], '1')}"
        )
        stem += "_exact"
        proof = exact_certificate(state)
        if identity in labels and proof["answer"] != labels[identity]:
            raise ValueError("Archived labels do not match the developed route.")
        out.extend(conditions(stem, proof))
        out.append(admissions(f"{stem}_compatible", f"{stem}_evidence", w))
        out.extend(verdicts(stem, w, proof, general=False))
    return out


def emit_source(
    options: dict[str, str], _labels: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Visible options do not match the four proof terms.")
    out = []
    for identity, reading in report["sources"].items():
        stem = f"{PREFIX}_{identity}"
        proof = reading["proof"]
        e, w = f"{stem}_evidence", f"{stem}_world"
        out.extend(conditions(stem, proof))
        out.append(admissions(f"{stem}_compatible", e, w))
        out.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, Admits {e} w",
                product([w, f"{stem}_compatible"]),
            )
        )
        out.extend(verdicts(stem, "w", proof, general=True))
    return out


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    check_geometry,
    archived,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
