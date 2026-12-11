"""Bind the tray photos, measured circle footprints, and complete planar fit proof."""

from itertools import product
from math import hypot
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    CAMERAS,
    CAPTURE_WORLDS,
    FOOT_MARK_HEIGHT,
    FOOT_MARK_INSET,
    LABELS,
    LEG_X,
    LEG_Y,
    OPTIONS,
    QUERY,
    RUG_HEIGHT,
    RUG_THICKNESS,
    SCALE,
    TABLE_Z,
)
from .measure import measure

PREFIX = "potting_table_mats"
ROLES = {1: "table", 2: "left", 4: "right"}
SIDES = ("left", "right")
COLORS = {"left": "Green", "right": "Plum"}
SHOES = {
    "charcoal": (-1, -1),
    "cream": (-1, 1),
    "ochre": (1, -1),
    "clay": (1, 1),
}


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["case_worlds"][variant]] for variant in VARIANTS}


def midpoint(bounds: list[int]) -> float:
    return sum(bounds) / 2


def overlap(a: list[int], b: list[int]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def stool_board_occludes(board_um: list[list[int]]) -> bool:
    eye, look, span, (width, height) = CAMERAS["stool"]
    dy, dz = look[1] - eye[1], look[2] - eye[2]
    slope = dy / -dz
    ay = -dz / hypot(dy, dz)
    az = dy / hypot(dy, dz)
    z = board_um[2][1] / 1_000_000
    signs = (-1, 1)
    for sx, sy in product(signs, repeat=2):
        qx = sx * span / 2
        offset = sy * span / 2 * height / width
        qy = eye[1] + offset * ay + (eye[2] + offset * az - z) * slope
        if not all(
            bounds[0] < 1_000_000 * coord < bounds[1]
            for bounds, coord in zip(board_um[:2], (qx, qy), strict=True)
        ):
            return False
    return True


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != world["authored_layout"] or world["case_worlds"] != CAPTURE_WORLDS:
        raise ValueError("Evaluated potting-table geometry and case layout diverge.")
    for variant in VARIANTS:
        geometry = world["evaluated_geometry"][variant]
        authored = layout["worlds"][CAPTURE_WORLDS[variant]]
        worktop = geometry["Potting table worktop"]["bounds_um"]
        mats = {}
        for side in SIDES:
            name = COLORS[side]
            mesh = geometry[f"{name} round floor mat"]
            rim = mesh["rim_um"]
            x, y = [midpoint(b) for b in mesh["bounds_um"][:2]]
            radial = [hypot(v[0] - x, v[1] - y) for v in rim]
            z = (RUG_HEIGHT[side] + RUG_THICKNESS / 2) * 1_000_000
            expect_x, expect_y, radius = [1000 * v for v in authored["mats"][side]]
            if (
                max(
                    abs(a - b)
                    for a, b in zip(
                        (x, y, min(radial), max(radial)),
                        (expect_x, expect_y, radius, radius),
                        strict=True,
                    )
                )
                > 600
            ):
                raise ValueError(
                    "The circular footprint leaves the corresponding disk."
                )
            if len(rim) != 160 or max(abs(v[2] - z) for v in rim) > 2:
                raise ValueError("The complete mat must lie in one known floor plane.")
            if any(
                not (w[0] < m[0] and m[1] < w[1])
                for m, w in zip(mesh["bounds_um"][:2], worktop[:2], strict=True)
            ):
                raise ValueError("A rim protrudes outside the solid upper worktop.")
            mats[side] = mesh["bounds_um"]

        for role, other in (("left", "right"), ("right", "left")):
            eye, _, span, (width, height) = CAMERAS[role]
            widest = span * width / height / 2
            unobserved_x = [a / 1_000_000 for a in mats[other][0]]
            if overlap([eye[0] - widest, eye[0] + widest], unobserved_x):
                raise ValueError("A floor camera exposes both mat footprints.")

        for color, (lr, fb) in SHOES.items():
            shoe = geometry[f"Indexed leg floor shoe {color}"]["bounds_um"]
            screw = geometry[f"Visible floor-shoe screw {color}"]["bounds_um"]
            cap = geometry[f"Indexed leg head on worktop {color}"]["bounds_um"]
            x, y = 1_000_000 * SCALE * LEG_X * lr, 1_000_000 * SCALE * LEG_Y * fb
            if any(
                abs(midpoint(part[axis]) - goal) > 2
                for part in (shoe, cap)
                for axis, goal in enumerate((x, y))
            ):
                raise ValueError("A top marker leaves its registered leg shoe.")
            if (
                max(
                    abs(midpoint(screw[0]) - x),
                    abs(midpoint(screw[1]) - y + fb * FOOT_MARK_INSET * 1_000_000),
                    abs(screw[2][1] - FOOT_MARK_HEIGHT * 1_000_000),
                )
                > 2
            ):
                raise ValueError("A visible lower calibration screw moved.")

        footmaps = {}
        for letter, name in OPTIONS.items():
            item = geometry[f"{name} full tray base"]["bounds_um"]
            coords = authored["trays"][letter]
            if any(
                abs(a - 1000 * b) > 550
                for side in range(2)
                for a, b in zip(item[side], coords[side], strict=True)
            ):
                raise ValueError(f"The rendered {name} tray has a different footprint.")
            if abs(item[2][0] - TABLE_Z * 1_000_000) > 2:
                raise ValueError("A named tray does not sit on the shared top level.")
            footmaps[letter] = item
        for name, obj in geometry.items():
            if not name.startswith("Clutter "):
                continue
            bbox = obj["bounds_um"]
            if bbox[2][1] > TABLE_Z * 1_000_000:
                if any(
                    all(overlap(bbox[i], item[i]) for i in (0, 1))
                    for item in footmaps.values()
                ):
                    raise ValueError(
                        f"Table clutter covers part of a queried tray: {name}."
                    )
            elif any(
                overlap(bbox[0], mat[0]) and overlap(bbox[1], mat[1])
                for mat in mats.values()
            ):
                raise ValueError(f"Floor clutter overlaps a mat footprint: {name}.")

        seat = geometry["Raised circular slate-blue stool seat"]["bounds_um"]
        board = geometry["Pale carrier board underneath the stored stool"]["bounds_um"]
        if seat[2][0] < 400_000 or not stool_board_occludes(board):
            raise ValueError(
                "The supplemental stool camera exposes the true shared boundaries."
            )
    return [
        "The evaluated floor circles lie beneath the opaque table. Each side camera frames exactly its own mat.",
        "Matched caps and foot screws put all four rectangular tray bases and both mat centers into a common plan.",
        "The clutter leaves every queried footprint clear. The raised stool sits on a carrier that hides the real mat margins from its camera.",
    ]


def far(a: list[int], c: list[int]) -> int:
    return max(c[1] - a[0], a[1] - c[0])


def near(a: list[int], c: list[int]) -> int:
    return max(0, a[0] - c[1], c[0] - a[1])


def verdict_bands(bands: Record, answer: str) -> Record:
    verdicts = {}
    for letter, (x0, x1, y0, y1) in bands["trays"].items():
        evaluated = {}
        for side, (cx, cy, radius) in bands["mats"].items():
            extent = (
                [min(x0[0], x1[0]), max(x0[1], x1[1])],
                [min(y0[0], y1[0]), max(y0[1], y1[1])],
            )
            fit = radius[0] - hypot(far(extent[0], cx), far(extent[1], cy))
            misses = [
                (hypot(near(a, cx), near(b, cy)) - radius[1], bool(i), bool(j))
                for i, a in enumerate((x0, x1))
                for j, b in enumerate((y0, y1))
            ]
            miss, ux, uy = max(misses)
            evaluated[side] = {"fit_mm": fit, "miss_mm": miss, "ux": ux, "uy": uy}
        if letter == answer:
            margin = min(record["fit_mm"] for record in evaluated.values())
            if margin <= 0:
                raise ValueError(
                    "The selected tray is unresolved over the full visible source bands."
                )
            verdicts[letter] = {
                "method": "fitsFromBounds",
                "margin_mm": round(margin, 3),
            }
        else:
            side = max(evaluated, key=lambda side: evaluated[side]["miss_mm"])
            selected = evaluated[side]
            if selected["miss_mm"] <= 0:
                raise ValueError(
                    f"Rejected tray {letter} has no certified outside corner."
                )
            verdicts[letter] = {
                "method": f"miss{side.title()}FromBounds",
                "corner": [selected["ux"], selected["uy"]],
                "margin_mm": round(selected["miss_mm"], 3),
            }
    return verdicts


def source(root: Path, layout: Record, world: Record) -> Record:
    marks = read_json(root / "private/observations.json")
    images = original_images(root)
    bindings = {(r["variant"], r["view"]): r["sha256"] for r in world["captures"]}
    result = {}
    for variant in VARIANTS:
        observed = marks[variant]
        state = layout["worlds"][CAPTURE_WORLDS[variant]]
        if [r["view"] for r in images[variant]] != list(ROLES):
            raise ValueError("The selected photos must be the table and both mat arcs.")
        for r in images[variant]:
            index, digest = r["view"], r["sha256"]
            if (
                digest != observed["image_sha256"][str(index)]
                or digest != bindings[variant, index]
            ):
                raise ValueError(
                    "A measured arc or tray view belongs to different RGB."
                )
        bands = measure(observed)
        for key in ("mats", "trays"):
            for name, bound in bands[key].items():
                ground = state[key][name]
                if key == "trays":
                    ground = ground[0] + ground[1]
                if any(
                    not b[0] <= value <= b[1]
                    for b, value in zip(bound, ground, strict=True)
                ):
                    raise ValueError(
                        f"The evaluated {name} geometry moved outside its source marks."
                    )
        result[variant] = {
            "marks": observed,
            "bands": bands,
            "verdict_guards": verdict_bands(bands, state["answer"]),
        }
    return result | {
        "model": "The worktop and floor are horizontal. Four colored table caps directly match the raised leg shoes in the separate floor photographs. The span of the visible inward screws defines each floor pixel scale. A plane-height correction uses each mat surface and screw head to place the measured rim in the same metric chart. Screw and tray marks carry a 1.25-pixel allowance. The fitted rim center and radius carry a 1.45-pixel allowance. The accepted footprint lies within both discs uniformly across these intervals. Each rejected rectangle has an outer corner past at least one disc."
    }


def row(fields: list) -> str:
    return "⟨" + ", ".join(str(value) for value in fields) + "⟩"


def by_site(values: list[str]) -> str:
    branches = [
        f"if k = {index} then {value} else" for index, value in enumerate(values[:-1])
    ]
    return "fun k => " + " ".join([*branches, values[-1]])


def world_term(state: Record) -> str:
    circles = [row(state["mats"][side]) for side in SIDES]
    trays = by_site(
        [
            row(state["trays"][letter][0] + state["trays"][letter][1])
            for letter in OPTIONS
        ]
    )
    return row([*circles, trays])


def observation_term(bands: Record) -> str:
    circles = [row([row(part) for part in bands["mats"][side]]) for side in SIDES]
    trays = by_site(
        [row([row(part) for part in bands["trays"][letter]]) for letter in OPTIONS]
    )
    return row([*circles, trays])


def verdict(world: str, answer: str) -> str:
    return " ∧ ".join(
        ("" if letter == answer else "¬ ") + f"Fits {world} {index}"
        for index, letter in enumerate(OPTIONS)
    )


def proof_text(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    output = ["open PottingTableMats"]
    for variant in VARIANTS:
        prefix = f"{PREFIX}_{variant}"
        world, obs = f"{prefix}_world", f"{prefix}_evidence"
        answer = answers[variant]
        output.append(
            f"def {world} : World := {world_term(layout['worlds'][CAPTURE_WORLDS[variant]])}"
        )
        output.append(
            f"def {obs} : Observation := {observation_term(evidence[variant]['bands'])}"
        )
        output.append(
            f"theorem {prefix}_gt : {verdict(world, answer)} := by decide\n#print axioms {prefix}_gt"
        )
        output.append(
            f"theorem {prefix}_observes : Admits {obs} {world} := by\n"
            "  unfold Admits MatSeen TraysSeen SpatialProofs.Interval.Contains\n"
            f"  decide\n#print axioms {prefix}_observes"
        )
        for index, letter in enumerate(OPTIONS):
            name = option_name(prefix, letter)
            proof = evidence[variant]["verdict_guards"][letter]
            goal = ("" if letter == answer else "¬ ") + f"Fits w {index}"
            if letter == answer:
                guards = "(by decide) (by decide)"
            else:
                ux, uy = (str(x).lower() for x in proof["corner"])
                guards = f"{ux} {uy} (by decide)"
            output.append(
                f"theorem {name} (w : World) (seen : Admits {obs} w) : {goal} := by\n"
                f"  exact {proof['method']} seen {guards}\n#print axioms {name}"
            )
        joined = row([f"{option_name(prefix, letter)} w seen" for letter in OPTIONS])
        output.append(
            f"theorem {prefix}_source (w : World) (seen : Admits {obs} w) : "
            f"{verdict('w', answer)} := {joined}\n#print axioms {prefix}_source"
        )
        index = tuple(OPTIONS).index(answer)
        name = f"{prefix}_entire_base"
        output.append(
            f"theorem {name} (w : World) (seen : Admits {obs} w) (x y : Int)\n"
            f"    (xl : (w.tray {index}).left ≤ x) (xu : x ≤ (w.tray {index}).right)\n"
            f"    (yl : (w.tray {index}).bottom ≤ y) (yu : y ≤ (w.tray {index}).top) :\n"
            "    Inside w.leftMat x y ∧ Inside w.rightMat x y := by\n"
            f"  exact wholeRectFromBounds (k := {index}) seen (by decide) (by decide) xl xu yl yu\n"
            f"#print axioms {name}"
        )
    for missing in ("left", "right", "table"):
        state_name = f"without_{missing}"
        world, obs = f"{PREFIX}_{state_name}", f"{PREFIX}_base_evidence"
        output.append(
            f"def {world} : World := {world_term(layout['worlds'][state_name])}"
        )
        checks = {
            "left": f"MatSeen {obs}.leftMat {world}.leftMat",
            "right": f"MatSeen {obs}.rightMat {world}.rightMat",
            "table": f"TraysSeen {obs} {world}",
        }
        kept = " ∧ ".join(claim for key, claim in checks.items() if key != missing)
        name = f"{PREFIX}_omission_{missing}"
        output.append(
            f"theorem {name} : {kept} ∧ {verdict(world, LABELS[state_name])} := by\n"
            "  simp only [MatSeen, TraysSeen, SpatialProofs.Interval.Contains]\n"
            f"  decide\n#print axioms {name}"
        )
    world = f"{PREFIX}_base_world"
    center_checks = " ∧ ".join(
        f"Inside {world}.leftMat ({x}) ({y}) ∧ Inside {world}.rightMat ({x}) ({y})"
        for x, y in ((74, -217), (-74, 589))
    )
    for suffix, claim in {
        "center_only_trap": f"{center_checks} ∧ ¬ Fits {world} 1 ∧ ¬ Fits {world} 2",
        "stool_decoy": f"RectFits ⟨0, 0, {layout['stool_radius_mm']}⟩ ({world}.tray 3) ∧ "
        f"¬ RectFits ⟨0, 0, {layout['stool_radius_mm']}⟩ ({world}.tray 0)",
    }.items():
        name = f"{PREFIX}_{suffix}"
        output.append(f"theorem {name} : {claim} := by decide\n#print axioms {name}")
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
