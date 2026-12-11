"""Bind actual RGB observations and manifold billet geometry to the Lean case."""

from math import hypot
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_043_resin_sections.layout import (
    CORE,
    OPTIONS,
    QUERY,
    geometry,
    state_for,
    xyz,
)
from .metrics import plane_at, source_record, world_record
from .rgb import read_packet

PREFIX = "resin_sections"
MATERIALS = ("Clay wedge", "Blue wedge", "Ivory wedge")


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if (
        rendered["stage"] != "dressed"
        or rendered["authored_layout"] != layout
        or layout != geometry()
    ):
        raise ValueError("Measurements refer to another fixture configuration.")
    seen = set()
    for capture in rendered["captures"]:
        row = capture["findings"]
        role, name = state_for(capture["variant"], capture["view"])
        if (
            row["role"] != role
            or row["state"] != name
            or row["device"] != "CPU"
            or row["camera_type"] != "ORTHO"
        ):
            raise ValueError("Capture and registered physical camera disagree.")
        seen.add((name, role))
        state = layout["states"][name]
        planes = ((0, 0, 0), state["lower"], state["upper"], (16, 0, 0))
        for index, material in enumerate(MATERIALS):
            exact = [
                xyz((x, y, float(plane_at(p, (x, y)))))
                for p in planes[index : index + 2]
                for x, y in ((0, 0), (12, 0), (12, 12), (0, 12))
            ]
            got = row["resin_mesh_vertices_m"][material]
            if len(got) != len(exact) or any(
                abs(a - b) > 1e-6
                for p, q in zip(got, exact, strict=True)
                for a, b in zip(p, q, strict=True)
            ):
                raise ValueError(
                    "Evaluated resin mesh vertices do not realize the declared solid."
                )
        if role > 3:
            continue
        data = layout["witnesses"][role - 1]
        x, y = data["xy"]
        tangent = 1 if role == 3 else 2
        low, high = (float(plane_at(state[p], (x, y))) for p in ("lower", "upper"))
        r = layout["hole_radius"]
        heights = (
            state.get("round_holes", data["holes"]) if role == 1 else data["holes"]
        )
        for z, hits in zip(heights, row["pixels"]["port_ray_casts"], strict=True):
            low_clear = r * hypot(1, state["lower"][tangent])
            high_clear = r * hypot(1, state["upper"][tangent])
            target = 0 if z < low else (2 if z > high else 1)
            g = (
                low - z - low_clear,
                min(z - low - low_clear, high - z - high_clear),
                z - high - high_clear,
            )[target]
            if (
                g <= 0
                or len(hits) != 25
                or any(ray[0] != MATERIALS[target] for ray in hits)
            ):
                raise ValueError(
                    "A complete circular bore fails its exact material or evaluated ray checks."
                )
    required = {(state, role) for state in ("base", "twin") for role in CORE}
    if not required <= seen:
        raise ValueError(
            "The checked world needs all five registered camera roles in both complete packets."
        )
    return [
        "All six states use the same three-piece 240 by 240 by 320 mm solid and one registered machining fixture. Every recorded orthographic capture used CPU Cycles.",
        "The eight evaluated vertices of each volumetric wedge agree with the plane and solid endpoints to 1 micrometre. At every exposed port, the affine seam remains outside the whole circular footprint. Twenty-five mesh rays per port independently hit its one actual wedge material.",
        "Four exact affine corner certificates per world give strict planar seam order and exclude gaps or seams outside the solid throughout the convex billet.",
    ]


def labels(world: Record) -> dict[str, str]:
    layout = world["authored_layout"]
    return {k: world_record(layout, k)["answer"] for k in ("base", "twin")}


def source(root: Path, layout: Record, _world: Record) -> Record:
    sources = {}
    for name, items in original_images(root).items():
        if [i["view"] for i in items] != list(CORE):
            raise ValueError(
                "The five necessary observations must appear in their reviewed order."
            )
        paths = {i["view"]: image_path(root, i["path"]) for i in items}
        read = source_record(read_packet(paths, name))
        if read["answer"] != world_record(layout, name)["answer"]:
            raise ValueError(
                "Independently read RGB and exact physical world disagree."
            )
        sources[name] = read
    return {
        "sources": sources,
        "model": "Rational affine height planes and continuous rectangular short sides on the common level cut.",
    }


def group(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def table(parts: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(parts) + "].get i)"


def triple_int(parts: list[int]) -> str:
    return group(list(map(str, parts)))


def box(parts: list[list[int]]) -> str:
    return group([triple_int(p) for p in parts])


def vertex(values: tuple[int, list[int]]) -> str:
    den, weights = values
    return group([str(den), triple_int(weights)])


def world_def(data: Record) -> str:
    panels = [
        group([vertex(v) for v in data["panels"][key]["weights"]]) for key in OPTIONS
    ]
    return group(
        [
            str(data["den"]),
            triple_int(data["lower"]),
            triple_int(data["upper"]),
            str(data["cut"]),
            table(panels),
        ]
    )


def source_def(data: Record) -> str:
    panels = [
        group([box(v["weights"]) for v in data["panels_bounds"][key]["vertices"]])
        for key in OPTIONS
    ]
    return group(
        [box(data["lower"]), box(data["upper"]), triple_int(data["cut"]), table(panels)]
    )


def bool_term(value: bool | int) -> str:
    return "true" if value else "false"


def claim(w: str, i: int, positive: bool) -> str:
    form = f"answer {w} {i}"
    return form if positive else f"¬ {form}"


def world_tactic(w: str, number: int, verdict: Record) -> str:
    if verdict["answer"]:
        near, far = map(bool_term, verdict["endpoints"])
        return f"by\n  constructor\n  · apply atEnd {near} <;> decide\n  · apply atEnd {far} <;> decide"
    high = bool_term(verdict["seam"])
    position = "near" if verdict["side"] == 0 else "far"
    field = 1 + verdict["side"]
    return (
        f"by\n  intro supposed\n  exact edgeMissing (w := {w}) "
        f"(p := ({w}.panels {number}).{position}Left) (q := ({w}.panels {number}).{position}Right) "
        f"{high} (by decide) (by decide) supposed.{field}"
    )


def emit_world(layout: Record, archived: dict[str, str], _report: Record) -> list[str]:
    stamps = ["open ResinSections", "set_option maxHeartbeats 2000000"]
    for identity in layout["states"]:
        data = world_record(layout, identity)
        if identity in archived and data["answer"] != archived[identity]:
            raise ValueError("World record disagrees with its archived option set.")
        stem = f"{PREFIX}_{identity}"
        w = f"{stem}_world"
        stamps.append(f"def {w} : World := {world_def(data)}")
        corners = [f"(physicalAt {w} {vertex(p)})" for p in data["physical"]]
        stamps.append(theorem(f"{stem}_physical", " ∧ ".join(corners)))
        goals, members = [], []
        for index, letter in enumerate(OPTIONS):
            verdict = data["panels"][letter]["verdict"]
            name = f"{stem}_world_{letter.lower()}"
            prop = claim(w, index, verdict["answer"])
            stamps.append(theorem(name, prop, world_tactic(w, index, verdict)))
            goals.append(f"({prop})")
            members.append(name)
        stamps.append(theorem(f"{stem}_gt", " ∧ ".join(goals), group(members)))
    return stamps


def source_tactic(index: int, verdict: Record) -> str:
    if verdict["answer"]:
        args = " ".join(map(bool_term, verdict["endpoints"]))
        return f"fun other observed => acceptedSource (w := other) observed {index} {args} (by decide)"
    s, t = bool_term(verdict["side"]), bool_term(verdict["seam"])
    return f"fun other observed => rejectedSource (w := other) observed {index} {s} {t} (by decide)"


def check_vertices() -> str:
    return """  intro i s t
  have casesI : i.val = 0 ∨ i.val = 1 ∨ i.val = 2 ∨ i.val = 3 := by omega
  rcases casesI with hh|hh|hh|hh
  · have eq : i = 0 := Fin.ext hh
    subst i
    cases s <;> cases t <;> decide
  · have eq : i = 1 := Fin.ext hh
    subst i
    cases s <;> cases t <;> decide
  · have eq : i = 2 := Fin.ext hh
    subst i
    cases s <;> cases t <;> decide
  · have eq : i = 3 := Fin.ext hh
    subst i
    cases s <;> cases t <;> decide"""


def emit_source(
    options: dict[str, str], _archived: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("Option text changed without a corresponding proof map.")
    stamps = []
    for identity, data in report["sources"].items():
        stem = f"{PREFIX}_{identity}"
        w = f"{stem}_world"
        e = f"{stem}_evidence"
        stamps.append(f"def {e} : Evidence := {source_def(data)}")
        compatible = (
            "by\n  refine ⟨by decide, by decide, by decide, by decide, ?_⟩\n"
            + check_vertices()
        )
        stamps.append(theorem(f"{stem}_compatible", f"Admits {e} {w}", compatible))
        stamps.append(
            theorem(
                f"{stem}_exists", f"∃ w, Admits {e} w", group([w, f"{stem}_compatible"])
            )
        )
        goals, members = [], []
        for index, letter in enumerate(OPTIONS):
            verdict = data["panels_bounds"][letter]["verdict"]
            name = option_name(stem, letter)
            prop = claim("other", index, verdict["answer"])
            stamps.append(
                theorem(
                    name,
                    f"∀ other, Admits {e} other → {prop}",
                    source_tactic(index, verdict),
                )
            )
            goals.append(f"({prop})")
            members.append(f"{name} other observed")
        target = f"∀ other, Admits {e} other → " + " ∧ ".join(goals)
        stamps.append(
            theorem(f"{stem}_source", target, "fun other observed => " + group(members))
        )
    for index, name in enumerate(
        ("twin", "square", "diamond", "height", "rotate"), start=1
    ):
        world = f"{PREFIX}_{name}_world"
        evidence = f"{PREFIX}_base_evidence"
        branches = [
            f"Or.{'inl' if view == index else 'inr'} (by decide)" for view in CORE[:4]
        ]
        after = "Or.inl (by decide)" if index == 5 else "?_"
        proof = "by\n  refine " + group(["by decide", *branches, after])
        if index != 5:
            proof += "\n  apply Or.inr\n" + check_vertices()
        stamps.append(
            theorem(
                f"{PREFIX}_omit_{index}",
                f"MatchesOmission {evidence} {world} {index}",
                proof,
            )
        )
    return stamps


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    check_geometry,
    labels,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
