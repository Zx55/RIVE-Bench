"""Bind the independent measured head and routing cues to all option theorems."""

from collections import deque
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_065_stoneyard_stopboards.geometry import (
    CELLS,
    CORE,
    OPTIONS,
    ROLES,
    WORLD,
    World,
)
from spatial_benchmark.dataset.cases.case_065_stoneyard_stopboards.layout import (
    ADDITIONAL_STATES,
    QUERY,
    STATES,
    geometry,
    which,
)
from .occlusion import camera_guards
from .rgb import read

PREFIX = "stoneyard"
SCOPE = STATES | {f"omit_{state}": state for state in ADDITIONAL_STATES}
NAMES = ("a", "b", "c", "d", "west", "east")


def check_geometry(plan: Record, render: Record) -> list[str]:
    if (
        plan != geometry()
        or render["authored_layout"] != plan
        or render["stage"] != "dressed"
    ):
        raise ValueError(
            "The audited physical yard and actual native capture pool differ."
        )
    visited = set()
    for row in render["captures"]:
        role, state = which(row["variant"], row["view"])
        x = row["findings"]
        if (x["role"], x["state"], x["render_device"], x["camera_type"]) != (
            role,
            state,
            "CPU",
            "ORTHO",
        ):
            raise ValueError(
                "A production photograph does not match the locked orthographic camera."
            )
        w = WORLD[state]
        p = x["parts"]
        if role == 1:
            if (
                p["feed"] != w.feed
                or p["plugged"] == p["feed"]
                or p["terminating_intake_width_m"] < 0.20
            ):
                raise ValueError(
                    "The native selector lost its single open intake and physically sealed spare."
                )
        elif role in (2, 3):
            expected = (
                {"a": 28, "b": 28, "west": w.west}
                if role == 2
                else {"c": 28, "d": 28, "east": w.east}
            )
            if (
                {name: t["crest_true_cm"] for name, t in p["staffs"].items()}
                != expected
                or p["rim_cm"] < 124
                or not p["actual_leak_free_dividers"]
                or max(p["floor_height_cm"]) >= 25
            ):
                raise ValueError(
                    "The fixed visible staffs must contact the actual bay sill blocks."
                )
        elif role == 4:
            if (
                not p["surface_is_single_level"]
                or p["head_actual_cm"] != w.head
                or p["gauge_datum_cm"] != 0
            ):
                raise ValueError(
                    "The source height does not use the physical yard datum."
                )
        elif role == 5:
            if (
                p["chosen"] != w.seat
                or p["unused"] == p["chosen"]
                or p["continuous_cassette_bottom_width_m"] <= 1
                or p["seal_top_cm"] <= 124
                or p["seal_bottom_cm"] >= 12
                or set(p["ports"]) != {"K", "L", "R"}
            ):
                raise ValueError(
                    "The physical U contains an open gap or the unused end is not closed."
                )
        elif (
            not p["four_separate_boards"]
            or min(p["positive_seal_width_m"], 0.10) < 0.10
        ):
            raise ValueError(
                "The supplementary view must show four individually fitted closure plates."
            )
        visited.add((role, state))
    if visited not in (
        {(r, s) for r in ROLES for s in STATES.values()},
        {(r, s) for r in ROLES for s in WORLD},
    ):
        raise ValueError("Missing complete photographed control worlds.")
    guards = camera_guards()
    return [
        "Continuous, sealed masonry dividers and low throats reproduce the five basin units with a high enclosing rim.",
        "The removable copper feed elbow joins one inlet at a time. The other inlet terminates at a solid physical cap.",
        "A single nonzero-width U cassette serves the observed neighboring ports. Its unused gallery mouth is plugged above and below all test levels.",
        "The dry crest indicators and the transparent water-level chart use the same signed vertical elevation scale.",
        f"The off-frame alternatives and fixed roofs close all held direct sightlines. Minimum modeled strip guard {min(guards.values()):.3f} m.",
    ]


def exact_centers(w: World) -> Record:
    return {
        "head": w.head,
        "a": 28,
        "b": 28,
        "c": 28,
        "d": 28,
        "west": w.west,
        "east": w.east,
        "rim": 124,
    }


def safe_bands(result: Record) -> dict[str, list[int]]:
    margins = {k: [round(value) - 3, round(value) + 3] for k, value in result.items()}
    h = margins["head"]
    if h[1] >= margins["rim"][0] or any(
        not (margins[k][1] < h[0] or h[1] <= margins[k][0]) for k in NAMES
    ):
        raise ValueError(f"Unresolved visible signed crest comparison: {margins}")
    return margins


def shape(
    state: str,
    ps: dict[int, Path],
    captures: dict[int, Record],
    width: int | None = None,
) -> Record:
    w = WORLD[state]
    p = {
        str(i): read(i, q, captures[i]["findings"]["readout"], width)
        for i, q in ps.items()
        if i in CORE
    }
    if p["1"]["feed"] != w.feed or p["5"]["seat"] != w.seat:
        raise ValueError(
            "The actual branch connection does not agree with the proposed world."
        )
    heights = {k: v["measured_cm"] for i in ("2", "3") for k, v in p[i].items()}
    heights["head"] = p["4"]["measured_cm"]
    heights["rim"] = 124
    exact = exact_centers(w)
    if set(exact) != set(heights) or any(
        abs(v - exact[k]) > 3 for k, v in heights.items()
    ):
        raise ValueError(
            f"The native image heights disagree with actual tested sills: {heights} against {exact}"
        )
    bands = safe_bands(heights)
    # Keep the external wall height as a visible broad guard anchored by the
    # numbered 120 mark and the top strip beside it.
    bands["rim"] = [117, 131]
    for k, v in exact.items():
        if not bands[k][0] <= v <= bands[k][1]:
            raise ValueError(
                "The rendered exact world must inhabit the measured bands."
            )
    return {
        "feed": p["1"]["feed"],
        "seat": p["5"]["seat"],
        "bands": bands,
        "raw_cm": heights,
        "roles": p,
        "answer": w.answer(),
    }


def source(root: Path, _plan: Record, render: Record) -> Record:
    items = original_images(root)
    controls = root / "private/control-originals"
    out = {}
    for name, state in SCOPE.items():
        if name not in items and not controls.exists():
            continue
        ss = {
            r["findings"]["role"]: r
            for r in render["captures"]
            if r["findings"]["state"] == state
        }
        if name in items:
            if [r["view"] for r in items[name]] != list(CORE):
                raise ValueError(
                    "The proof core must be the five independent essential observations."
                )
            paths = {r["view"]: image_path(root, r["path"]) for r in items[name]}
        else:
            paths = {i: controls / state / f"{i:02}.png" for i in CORE}
        if any(sha(p.read_bytes()) != ss[i]["sha256"] for i, p in paths.items()):
            raise ValueError(
                "An evaluated original differs from its neutral capture receipt."
            )
        out[name] = shape(state, paths, ss)
    return {
        "scope": "Any sealed constant-head yard with the photographed feed/cassette attachments and physically compatible independent elevation bounds.",
        "measured": out,
    }


def archive(_plan: Record) -> dict[str, str]:
    return {name: WORLD[state].answer() for name, state in STATES.items()}


def syntax(items: list[str]) -> str:
    return "⟨" + ", ".join(items) + "⟩"


def pieces(v: dict, ranges: bool) -> str:
    def value(n: str) -> str:
        if ranges:
            return "(" + ", ".join(map(str, v[n])) + ")"
        return str(v[n])

    return syntax(
        [
            value("head"),
            "(fun t => (#v[" + ", ".join(value(n) for n in NAMES) + "]).get t)",
            value("rim"),
        ]
    )


def as_view(data: Record) -> str:
    return syntax(
        [
            str(CELLS.index(data["feed"])),
            str(CELLS.index(data["seat"])),
            pieces(data["bands"], True),
        ]
    )


def witnesses(state: str, gate: str) -> dict[str, list[str]]:
    info = WORLD[state]
    reached = {info.feed: [info.feed]}
    queue = deque([info.feed])
    while queue:
        u = queue.popleft()
        for e in info.routes():
            if not e.crest_cm < info.head or e.label == gate:
                continue
            if u == e.u and e.v not in reached:
                reached[e.v] = [*reached[u], e.v]
                queue.append(e.v)
            elif u == e.v and e.u not in reached:
                reached[e.u] = [*reached[u], e.u]
                queue.append(e.u)
    return reached


def connected(net: str, gate: int, sequence: list[str]) -> str:
    trace = f"(Reach.fed (n := {net}) (b := {gate}))"
    for v in sequence[1:]:
        trace = f"(Reach.pass {CELLS.index(v)} {trace} (by decide))"
    return trace


def isolated(net: str, gate: int, reached: dict[str, list[str]], site: str) -> str:
    cells = "[" + ", ".join(str(CELLS.index(v)) for v in sorted(reached)) + "]"
    return (
        f"(notReached (n := {net}) (b := {gate}) "
        f"(zone := fun t : Bay => ({cells} : List Bay).contains t) "
        f"(dest := {CELLS.index(site)}) (by decide) (by decide) (by decide))"
    )


def verdicts(stem: str, kind: str, state: str) -> list[str]:
    r = stem + ("_view" if kind == "source" else "_exact_view")
    name = stem if kind == "source" else stem + "_exact"
    h = "h" if kind == "source" else name + "_compatible"
    setup = f"∀ w, Admits {r} w → " if kind == "source" else ""
    intro = "fun w h => " if kind == "source" else ""
    w = "w" if kind == "source" else stem + "_world"
    net = f"(inferred {r})"
    lines = []
    props = []
    seen = []
    for i, gate in enumerate(OPTIONS):
        c = witnesses(state, gate)
        proof_name = option_name(name, gate)
        test = f"answer {w} {i}"
        evidence = f"(sameAnswer (b := {i}) {h} (by decide))"
        if "B" in c and "R" not in c:
            argument = syntax([connected(net, i, c["B"]), isolated(net, i, c, "R")])
            proof = f"{evidence}.mpr {argument}"
        else:
            test = "¬ " + test
            if "B" not in c:
                rejected = isolated(net, i, c, "B")
                false = f"{rejected} ({evidence}.mp accept).1"
            else:
                false = f"({evidence}.mp accept).2 {connected(net, i, c['R'])}"
            proof = f"fun accept => {false}"
        lines.append(theorem(proof_name, setup + test, intro + proof))
        props.append(f"({test})")
        seen.append(proof_name + (" w h" if kind == "source" else ""))
    aggregate = stem + ("_source" if kind == "source" else "_gt")
    lines.append(theorem(aggregate, setup + " ∧ ".join(props), intro + syntax(seen)))
    lines.append(
        theorem(
            name + "_rim_guard",
            setup + f"{w}.height.head < {w}.height.rim",
            intro + f"roomAboveHead {h} (by decide)",
        )
    )
    return lines


def emit_world(plan: Record, labels: dict[str, str], _observed: Record) -> list[str]:
    if plan != geometry():
        raise ValueError("Checked geometry refers to another yard.")
    result = [
        "open StoneYard",
        "set_option maxHeartbeats 10000000",
        "#print axioms StoneYard.sameNetwork",
        "#print axioms StoneYard.notReached",
    ]
    for name, state in SCOPE.items():
        s = f"{PREFIX}_{name}"
        w = WORLD[state]
        if name in labels and labels[name] != w.answer():
            raise ValueError("Canonical world labels changed.")
        spec = exact_centers(w)
        image = as_view(
            {
                "feed": w.feed,
                "seat": w.seat,
                "bands": {k: [v, v] for k, v in spec.items()},
            }
        )
        result.extend(
            [
                f"def {s}_world : World := {syntax(['1', str(CELLS.index(w.feed)), str(CELLS.index(w.seat)), pieces(spec, False)])}",
                f"def {s}_exact_view : Readings := {image}",
                theorem(
                    f"{s}_exact_compatible",
                    f"Admits {s}_exact_view {s}_world",
                    "by unfold Admits bounds; decide",
                ),
            ]
        )
        result.extend(verdicts(s, "world", state))
    return result


def emit_source(
    options: dict[str, str], _labels: dict[str, str], d: Record
) -> list[str]:
    if OPTIONS != options:
        raise ValueError("Option labels are not the actual individual boards.")
    result = []
    for name, data in d["measured"].items():
        s = f"{PREFIX}_{name}"
        state = SCOPE[name]
        w, r = s + "_world", s + "_view"
        result.extend(
            [
                f"def {r} : Readings := {as_view(data)}",
                theorem(
                    s + "_compatible",
                    f"Admits {r} {w}",
                    "by unfold Admits bounds; decide",
                ),
                theorem(
                    s + "_inhabited",
                    f"∃ w, Admits {r} w",
                    syntax([w, s + "_compatible"]),
                ),
            ]
        )
        result.extend(verdicts(s, "source", state))
        if name != "base":
            k = int(state) - 1
            rest = [
                "fun _ => rfl",
                "fun _ => ⟨rfl, rfl, rfl⟩",
                "fun _ => ⟨rfl, rfl, rfl⟩",
                "fun _ => rfl",
                "fun _ => rfl",
            ]
            rest[k] = "fun h => False.elim (h rfl)"
            result.append(
                theorem(
                    s + "_holds_rest",
                    f"SameRemaining {k} {PREFIX}_base_view {r}",
                    syntax(rest),
                )
            )
    return result


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    check_geometry,
    archive,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
