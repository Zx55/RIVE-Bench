"""Bind the selected footboard, measured path joins, and checked cut witnesses."""

from collections import deque
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.archives.archived_case_027_garden_footboard.layout import (
    OPTIONS,
    PRIVATE,
    PUBLIC,
    QUERY,
    SOURCE,
    geometry,
    population,
    removed,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

RECT = tuple[int, int, int, int]
STATES = {
    "base": ("base", "BD"),
    "twin": ("herb_reference", "ABC"),
    "arbor": ("arbor_reference", "ACD"),
    "broken": ("broken_arbor", "D"),
    "joined": ("connected_stub", "ABCD"),
    "swapped": ("swapped_pins", "ABC"),
}
DESTINATIONS = {"A": "greenhouse", "B": "arbor", "C": "compost", "D": "herbs"}
MARKS = {
    1: ("shed_apron", "arbor_apron", "herbs_apron"),
    2: ("bracket",),
    4: ("main_fascia", "herb_fascia"),
    6: ("stub_tip", "east_edge", "gap_floor"),
}


def labels(_world: Record) -> dict[str, str]:
    return {n: STATES[n][1] for n in ("base", "twin")}


def route_graph(state: str) -> dict[str, tuple[str, ...]]:
    excluded = removed(state)
    edges = [
        ("shed", "west"),
        ("west", "stub"),
        ("east", "greenhouse"),
        ("east", "compost"),
    ]
    if excluded != "arbor" and state != "broken_arbor":
        edges.append(("west", "arbor"))
    if excluded != "herbs":
        edges.append(("west", "herbs"))
    if excluded != "main":
        edges.append(("west", "east"))
    if state == "connected_stub":
        edges.append(("stub", "east"))
    verts = ("shed", "west", "arbor", "herbs", "stub", "east", "greenhouse", "compost")
    return {
        key: tuple(b if key == a else a for a, b in edges if key in (a, b))
        for key in verts
    }


def paths(graph: dict[str, tuple[str, ...]], start: str) -> dict[str, tuple[str, ...]]:
    found = {start: (start,)}
    pending = deque([start])
    while pending:
        current = pending.popleft()
        for n in graph[current]:
            if n not in found:
                found[n] = (*found[current], n)
                pending.append(n)
    return found


def overlap(a: RECT, b: RECT) -> bool:
    return max(a[0], b[0]) < min(a[1], b[1]) and max(a[2], b[2]) < min(a[3], b[3])


def patches(layout: Record, state: str) -> dict[str, RECT]:
    rectangles = {
        key: tuple(round(v * 1000) for v in b) for key, b in layout["paths"].items()
    }
    if state == "broken_arbor":
        a, b, _, d = rectangles["arbor_apron"]
        rectangles["arbor_apron"] = (a, b, 3160, d)
    if state == "connected_stub":
        rectangles["connected_stub"] = (894, 1501, -610, -230)
    for name, body in layout["boards"].items():
        if name == removed(state):
            continue
        x, y = (round(c * 1000) for c in body["center"])
        half_length = round(body["length"] * 500)
        half_width = round(body["width"] * 500)
        if body["heading"] == 90:
            rectangles[name] = (
                x - 308,
                x + half_width,
                y - half_length,
                y + half_length,
            )
        else:
            rectangles[name] = (
                x - half_length,
                x + half_length,
                y - half_width,
                y + 308,
            )
    return rectangles


def physical_destinations(layout: Record, state: str) -> set[str]:
    rects = patches(layout, state)
    exact = {
        a: tuple(b for b, v in rects.items() if a != b and overlap(r, v))
        for a, r in rects.items()
    }
    all_paths = paths(exact, "shed_apron")
    candidates = {
        "greenhouse": "greenhouse_apron",
        "arbor": "arbor_apron",
        "compost": "compost_apron",
        "herbs": "herb_apron",
    }
    return {name for name, patch in candidates.items() if patch in all_paths}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The frozen walkable rectangles changed.")
    captures = {(x["variant"], x["view"]): x for x in world["captures"]}
    expected = {("base", i) for i in (*PUBLIC, *PRIVATE)} | {
        ("twin", i) for i in PUBLIC
    }
    if set(captures) != expected or len(captures) != len(world["captures"]):
        raise ValueError("An original or held-view control is missing.")
    for (_variant, index), cap in captures.items():
        read = cap["findings"]
        state = population(cap["variant"], index)
        if (
            read["device"] != "CPU"
            or read["role"] != index % 10
            or read["world"] != state
            or read["removed"] != removed(state)
        ):
            raise ValueError(f"Wrong capture state at {cap['variant']}/{index}.")
        if (
            index % 10 == 2
            and read["visible_mesh"]["bracket"] != f"{removed(state)} bridge pin"
        ):
            raise ValueError(f"Bracket is not visible in {cap['variant']}/{index}.")
        if index % 10 == 4 and (
            read["visible_mesh"]["main_fascia"] != "main bridge pin"
            or read["visible_mesh"]["herb_fascia"] != "herbs bridge pin"
        ):
            raise ValueError(
                f"A comparison bracket is obstructed at {cap['variant']}/{index}."
            )
        if index % 10 == 6:
            material = read["visible_mesh"]["gap_floor"]
            required = (
                "Paving"
                if state == "connected_stub"
                else "Ground and drainage channels"
            )
            if material != required:
                raise ValueError(
                    f"The east view missed the decisive gap at {cap['variant']}/{index}: {material}."
                )

    for state, expected_answer in STATES.values():
        reach = paths(route_graph(state), "shed")
        declared = {DESTINATIONS[x] for x in expected_answer}
        if (
            physical_destinations(layout, state) != declared
            or set(reach).intersection(DESTINATIONS.values()) != declared
        ):
            raise ValueError(f"Footprint and compressed graph disagree in {state}.")
    return [
        "Every available region and board is an exact walkable rectangle. Their positive-area intersections reproduce the checked routes after the named board is absent.",
        "A cropped bottom view shows the cut-board bracket, and the two split boards have different pin colors in the north comparison.",
        "The west loop, desired west side paths, shared drain and main crossing register with the east garden glimpse.",
        "The east camera ray meets bare ground in the original gap behind the planter and paving in the continuation control.",
        "The stub reaches x=900 mm. The start of the east spine is x=1390 mm, leaving 490 mm of ground over their shared lateral range.",
    ]


def source(root: Path, _layout: Record, world: Record) -> Record:
    evidence = read_json(root / "observations.json")
    if sha((root / "inputs.json").read_bytes()) != evidence["inputs_sha256"]:
        raise ValueError("The private pin and paving observations have changed.")
    captures = {(c["variant"], c["view"]): c for c in world["captures"]}
    for variant, rows in original_images(root).items():
        if tuple(r["view"] for r in rows) != SOURCE:
            raise ValueError("Select west, below-board, marks, and east in that order.")
        state = evidence["variants"][variant]
        for image in rows:
            role = image["view"]
            annotation = state["views"][str(role)]
            capture = captures[variant, role]
            if (
                annotation["sha256"] != image["sha256"]
                or image["sha256"] != capture["sha256"]
            ):
                raise ValueError("A marked original differs from its selected PNG.")
            for key in MARKS[role]:
                surveyed = annotation["pixels"][key]
                exact = capture["findings"]["marks"][key]
                if max(abs(a - b) for a, b in zip(surveyed, exact, strict=True)) > 32:
                    raise ValueError(
                        f"Image {role} {key} moved outside the stated mark range: {exact}"
                    )
    return evidence


def yn(x: bool) -> str:
    return "true" if x else "false"


def physical_marks(layout: Record, state: str) -> dict[str, tuple[bool, bool]]:
    flags = {}
    for name, board in layout["boards"].items():
        flip = state == "swapped_pins" and name in ("main", "herbs")
        flags[name] = (board["has_split"], board["has_brass_pin"] != flip)
    return flags


def pattern(name: str, flags: dict[str, tuple[bool, bool]]) -> str:
    rows = [f"def {name} : Board → Marks"]
    rows.extend(
        f"  | .{board} => ⟨{yn(split)}, {yn(brass)}⟩"
        for board, (split, brass) in flags.items()
    )
    return "\n".join(rows)


def proof_path(route: tuple[str, ...]) -> str:
    result = f"Path.refl .{route[-1]}"
    for site in reversed(route[1:]):
        result = f"Path.step (b := .{site}) (by decide) ({result})"
    return f"by exact {result}"


def proofs(layout: Record, answers: dict[str, str], _data: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("Expected the exact garden answer sets.")
    out = ["open Footboard"]
    for variant, (state, winner) in STATES.items():
        tag = f"garden_{variant}"
        shown = removed(state)
        out += [
            pattern(f"{tag}_marks", physical_marks(layout, state)),
            f"def {tag}_world : World := ⟨.{shown}, {tag}_marks, {yn(state != 'broken_arbor')}, {yn(state == 'connected_stub')}⟩",
        ]
        found = paths(route_graph(state), "shed")
        branches = "\n".join(
            f"  | .{site} => {yn(site in found)}" for site in route_graph(state)
        )
        out += [
            f"def {tag}_cut : Site → Bool\n{branches}",
            theorem(
                f"{tag}_cut_closed",
                f"∀ a b : Site, Edge {tag}_world a b = true → {tag}_cut a = true → {tag}_cut b = true",
                "by intro a b; cases a <;> cases b <;> decide",
            ),
        ]
        for i, key in enumerate(OPTIONS):
            dest = DESTINATIONS[key]
            positive = key in winner
            goal = f"Answer {tag}_world {i}"
            if positive:
                proof = proof_path(found[dest])
            else:
                goal = "¬ " + goal
                proof = f"by exact noPathAcrossCut {tag}_cut {tag}_cut_closed (by decide) (by decide)"
            out.append(theorem(f"{tag}_exact_{key.lower()}", goal, proof))
        goals = " ∧ ".join(
            f"{'' if letter in winner else '¬ '}Answer {tag}_world {i}"
            for i, letter in enumerate(OPTIONS)
        )
        witnesses = ", ".join(f"{tag}_exact_{letter.lower()}" for letter in OPTIONS)
        out.append(theorem(f"{tag}_gt", goals, f"by exact ⟨{witnesses}⟩"))

    out += [
        theorem("garden_stub_gap", "(900 : Int) < 1390 ∧ 400 ≤ (1390 : Int) - 900"),
        theorem(
            "garden_same_reference_after_pin_swap",
            "garden_base_marks garden_base_world.removing = garden_swapped_marks garden_swapped_world.removing",
        ),
    ]
    return out


def option_proofs(options: Record, answers: dict[str, str], obs: Record) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Bind the four destination names.")
    out = []
    for variant, answer in answers.items():
        tag = f"garden_{variant}"
        seeing = obs["variants"][variant]
        split = yn(seeing["reference_has_split"])
        brass = yn(seeing["reference_pin_brass"])
        arbor = yn(seeing["arbor_approach_continues"])
        stub = yn(seeing["stub_joins_east"])
        seen_marks = {
            name: tuple(flags) for name, flags in seeing["observed_board_marks"].items()
        }
        out += [
            pattern(f"{tag}_observed_marks", seen_marks),
            f"def {tag}_source_input : Observation := ⟨⟨{split}, {brass}⟩, {tag}_observed_marks, {arbor}, {stub}⟩",
            theorem(
                f"{tag}_compatible",
                f"Admits {tag}_source_input {tag}_world",
                "by\n  constructor\n  · rfl\n  · decide",
            ),
            theorem(
                f"{tag}_uniqueness",
                f"∀ b, {tag}_source_input.visibleMarks b = {tag}_source_input.reference → b = {tag}_world.removing",
                "by intro b; cases b <;> decide",
            ),
            theorem(
                f"{tag}_shared_graph",
                f"∀ w, Admits {tag}_source_input w → Edge w = Edge {tag}_world",
                f"by intro w h; exact graphFromObservations h {tag}_compatible {tag}_uniqueness",
            ),
        ]
        args = f"∀ (w : World), Admits {tag}_source_input w → "
        for i, key in enumerate(options):
            positive = key in answer
            text = f"{'' if positive else '¬ '}Answer w {i}"
            out.append(
                theorem(
                    option_name(tag, key),
                    args + text,
                    f"by intro w h; unfold Answer; rw [{tag}_shared_graph w h]; exact {tag}_exact_{key.lower()}",
                )
            )
        jointly = " ∧ ".join(
            f"{'' if key in answer else '¬ '}Answer w {i}"
            for i, key in enumerate(options)
        )
        proofs = ", ".join(f"{option_name(tag, key)} w h" for key in options)
        out.append(
            theorem(f"{tag}_source", args + jointly, f"by intro w h; exact ⟨{proofs}⟩")
        )
    return out


RECIPE = Recipe(
    QUERY,
    "garden",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
