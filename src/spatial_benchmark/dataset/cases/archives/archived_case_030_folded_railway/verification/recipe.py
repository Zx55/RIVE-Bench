"""Bind the exact installed rail meshes, marked colors, and folded join proof."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.archives.archived_case_030_folded_railway.layout import (
    BOARD_BOTTOM_SETBACK,
    BOARD_TOP_SETBACK,
    CAPTURE_WORLDS,
    HINGE_Z,
    LABELS,
    LATERAL_TOLERANCE_MM,
    OPTIONS,
    QUERY,
    RAIL_HEIGHT,
    RAIL_RADIUS,
    SPAN,
    TABLE_Z,
    TIP_RULER_COUNT,
    TIP_RULER_STEP_MM,
    TIP_RULER_T,
    TIP_SETBACK,
)
from .measure import PIXEL_ALLOWANCE, rectify

PREFIX = "folded_railway"
ROLES = {1: "overview", 2: "west", 4: "east"}
NAMES = {"west": ["Engine shed", "Station"], "east": ["Mill", "Goods yard"]}


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["case_worlds"][variant]] for variant in VARIANTS}


def state_tips(state: Record, side: str, lane: int) -> list[int]:
    return state["tips"][side][lane]


def endpoints(fixture: Record, side: int, lane: int) -> list[list[float]]:
    rails = [
        fixture["rails_um"][f"Leaf {side} route {lane} rail {direction}"]
        for direction in (-1, 1)
    ]
    return [
        [(a + b) / 2 for a, b in zip(*pair, strict=True)]
        for pair in zip(*rails, strict=True)
    ]


def bounds(vertices: list[list[int]], axis: int) -> tuple[int, int]:
    values = [row[axis] for row in vertices]
    return min(values), max(values)


def check_tip_rulers(flat: Record, raised: Record) -> None:
    half_count = TIP_RULER_COUNT // 2
    for side in (-1, 1):
        for index in range(-half_count, half_count + 1):
            name = f"Tip ruler {side} {index}"
            along_y = 1000 * index * TIP_RULER_STEP_MM
            y_positions = [
                sum(bounds(pose["structures_um"][name], 1)) for pose in (flat, raised)
            ]
            if any(abs(position - 2 * along_y) > 2 for position in y_positions):
                raise ValueError("A tip ruler's marked spacing changes between poses.")

            flat_z = bounds(flat["structures_um"][name], 2)
            raised_z = bounds(raised["structures_um"][name], 2)
            if flat_z[1] >= round((TABLE_Z + RAIL_HEIGHT - RAIL_RADIUS) * 1e6):
                raise ValueError("A tip ruler reaches the underside of the rails.")
            if abs(sum(raised_z) - round(2 * (HINGE_Z + TIP_RULER_T) * 1e6)) > 2:
                raise ValueError("A tip ruler has shifted away from the marked join.")


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != world["authored_layout"] or world["case_worlds"] != CAPTURE_WORLDS:
        raise ValueError("The native railway and verified layout do not match.")
    hinge_x, hinge_z = round(SPAN * 1e6), round(HINGE_Z * 1e6)
    table_z, rail_h = round(TABLE_Z * 1e6), round(RAIL_HEIGHT * 1e6)
    setback = round(TIP_SETBACK * 1e6)
    relief = (
        (SPAN - BOARD_TOP_SETBACK, HINGE_Z - TABLE_Z),
        (SPAN - BOARD_BOTTOM_SETBACK, HINGE_Z - TABLE_Z + 0.048),
        (SPAN - TIP_SETBACK, 2 * RAIL_RADIUS),
    )
    if any(t * t + h * h >= SPAN * SPAN for t, h in relief):
        raise ValueError(
            "A beveled timber edge or rail head can cross the docking plane during lowering."
        )
    for variant in VARIANTS:
        state_name = CAPTURE_WORLDS[variant]
        authored = layout["worlds"][state_name]
        taken = world["evaluated_geometry"][variant]
        flat, raised = taken["flat"], taken["raised"]
        check_tip_rulers(flat, raised)
        for side, sign in (("west", -1), ("east", 1)):
            for lane in range(2):
                path = endpoints(flat, sign, lane)
                standing = endpoints(raised, sign, lane)
                for (x, y, z), (rx, ry, rz) in zip(path, standing, strict=True):
                    expected = (
                        sign * (hinge_x + z - hinge_z),
                        y,
                        hinge_z + hinge_x - sign * x,
                    )
                    if (
                        max(
                            abs(a - b)
                            for a, b in zip(expected, (rx, ry, rz), strict=True)
                        )
                        > 2
                    ):
                        raise ValueError(
                            "The rendered leaf has moved apart from its rail-head hinge."
                        )
                    if abs(z - table_z - rail_h) > 1:
                        raise ValueError(
                            "A folded rail changes height within the bridge."
                        )
                (from_x, from_y, _), (to_x, to_y, _) = path[-22], path[-1]
                slope = (to_y - from_y) / (sign * (from_x - to_x))
                expected_y, expected_slope = state_tips(authored, side, lane)
                if abs(slope * 1000 - expected_slope) > 0.08:
                    raise ValueError(
                        "The straight end of a rail has a different tangent."
                    )
                if abs(to_y + setback * slope - expected_y * 1000) > 3:
                    raise ValueError(
                        "The extended rail head leaves its predicted join line."
                    )
                if abs(to_x - sign * setback) > 1:
                    raise ValueError("The two rails have an unexpected axial seam.")

                name = authored["terminals"][side][lane]
                for rail in (-1, 1):
                    approaching = flat["approaches_um"][
                        f"Approach {sign} {name} rail {rail}"
                    ]
                    root_track = flat["rails_um"][
                        f"Leaf {sign} route {lane} rail {rail}"
                    ][0]
                    if (
                        approaching[0] != root_track
                        or approaching[1][1:] != root_track[1:]
                    ):
                        raise ValueError(
                            "A fixed rail stops away from its hinge approach."
                        )
            paths = [endpoints(flat, sign, i) for i in range(2)]
            if (
                min(high[1] - low[1] for low, high in zip(*paths, strict=True))
                < 140_000
            ):
                raise ValueError("The two routes on one leaf can cross.")

        pins = [
            vertices
            for name, vertices in flat["structures_um"].items()
            if name.startswith("Bridge hinge pin")
        ]
        if len(pins) != 4 or any(sum(bounds(pin, 2)) != 2 * hinge_z for pin in pins):
            raise ValueError("The real axle of a hinge is absent or misplaced.")
        if hinge_z != table_z + rail_h + round(RAIL_RADIUS * 1e6):
            raise ValueError("The hinge axis fails to clear its fixed rails.")
        for name, vertices in flat["structures_um"].items():
            if not name.startswith("Clutter "):
                continue
            x, y = bounds(vertices, 0), bounds(vertices, 1)
            if (
                x[0] < hinge_x
                and x[1] > -hinge_x
                and y[0] < 640_000
                and y[1] > -640_000
            ):
                raise ValueError(
                    "Background clutter intrudes on the bridge swept volume."
                )
            if x[0] < 3_210_000 and x[1] > -3_210_000:
                if any(
                    y[0] < lane + 56_000 and y[1] > lane - 56_000
                    for lane in (-360_000, 350_000)
                ):
                    raise ValueError("Background clutter intrudes on a fixed approach.")
    return [
        f"Beneath the rails, both tip rulers keep their visible {TIP_RULER_STEP_MM} mm pitch in both poses.",
        "All eight evaluated rails have the exact observed rail-head fold and meet the four fixed approaches at hinge height.",
        "Rail track centers and terminal tangents from the final Blender meshes reach the predicted common plane across a 1 mm expansion seam.",
        "The two tracks on either bridge leaf stay separate, and all ordinary workshop clutter clears the bridge and fixed approaches.",
    ]


def verdict_checks(layout: Record, state: Record, bands: Record) -> Record:
    data = {}
    for letter, names in layout["options"].items():
        w_id, e_id = [
            state["terminals"][side].index(name)
            for side, name in zip(NAMES, names, strict=True)
        ]
        west, east = bands["west"][w_id], bands["east"][e_id]
        wlo, whi = west["lateral_mm"]
        elo, ehi = east["lateral_mm"]
        wslo, wshi = west["slope_per_mille"]
        eslo, eshi = east["slope_per_mille"]
        max_lateral = max(whi - elo, ehi - wlo)
        min_lateral = max(wlo - ehi, elo - whi, 0)
        if letter == state["answer"]:
            lateral_margin = LATERAL_TOLERANCE_MM - max_lateral
            direction_margin = 176 - max(abs(wslo + eslo), abs(wshi + eshi))
            if min(lateral_margin, direction_margin) <= 0 or wslo < 0 or eshi > 0:
                raise ValueError(
                    "The measured aligned pair lacks an accepted fit margin."
                )
            data[letter] = {
                "method": "fitsFromBounds",
                "position_margin_mm": lateral_margin,
                "tangent_margin_per_mille": direction_margin,
            }
        elif min_lateral >= LATERAL_TOLERANCE_MM:
            data[letter] = {
                "method": "missFromBounds",
                "position_margin_mm": min_lateral - LATERAL_TOLERANCE_MM,
            }
        elif wslo >= 0 and eslo >= 0 and wslo + eslo >= 177:
            data[letter] = {
                "method": "kinkFromBounds",
                "tangent_margin_per_mille": wslo + eslo - 177,
            }
        else:
            raise ValueError(f"One source possibility still admits option {letter}.")
    return data


def source(root: Path, layout: Record, world: Record) -> Record:
    marks = read_json(root / "private/observations.json")
    images = original_images(root)
    bindings = {(r["variant"], r["view"]): r["sha256"] for r in world["captures"]}
    result = {}
    for variant in VARIANTS:
        observed = marks[variant]
        state = layout["worlds"][CAPTURE_WORLDS[variant]]
        if [r["view"] for r in images[variant]] != list(ROLES):
            raise ValueError(
                "The three selected photos must be the overview and the installed leaves."
            )
        for r in images[variant]:
            index, digest = r["view"], r["sha256"]
            if (
                digest != observed["image_sha256"][str(index)]
                or digest != bindings[variant, index]
            ):
                raise ValueError(
                    "A source observation refers to a different photograph."
                )
        names = observed["overview"]["terminals"]
        if names != state["terminals"] or names != NAMES:
            raise ValueError(
                "The observed track labels no longer register to their hinges."
            )
        bands = {side: rectify(observed[side]) for side in NAMES}
        for side, tracks in bands.items():
            for lane, measure in enumerate(tracks):
                actual = state_tips(state, side, lane)
                if any(
                    not bounds[0] <= value <= bounds[1]
                    for bounds, value in zip(measure.values(), actual, strict=True)
                ):
                    raise ValueError(
                        "An evaluated tip or tangent lies outside the measured image bands."
                    )
        result[variant] = {
            "marks": observed,
            "bands": bands,
            "verdict_guards": verdict_checks(layout, state, bands),
        }
    return result | {
        "model": (
            f"The matched tip rulers expose the {TIP_RULER_STEP_MM} mm pitch and a central zero beside the steel caps. "
            "The two colored trim rails give a common lateral sign. "
            "The outer readout marks of each tip ruler calibrate the lateral scale. Four visible screw centers register the origin and the longitudinal scale at the height of the rail centers. "
            f"Marks have an independent {PIXEL_ALLOWANCE}-native-pixel band. "
            "Scanline center pairs give each final tangent and the visible cap center gives the common join position after extrapolating 0.5 mm. "
            f"The public test requires less than {LATERAL_TOLERANCE_MM} mm crosswise separation of track centers and a turn under 10 degrees. "
            "The admitted turn is below tangent 176/1000. The rejected kink exceeds tangent 177/1000."
        )
    }


def row(fields: list) -> str:
    return "⟨" + ", ".join(str(value) for value in fields) + "⟩"


def scene_term(west: list[str], east: list[str], swap: bool = False) -> str:
    sides = [
        f"fun i => if i = 0 then {routes[0]} else {routes[1]}"
        for routes in (west, east)
    ]
    return row([*sides, str(swap).lower()])


def world_term(state: Record) -> str:
    west, east = [[row(terms) for terms in state["tips"][side]] for side in NAMES]
    return scene_term(west, east, state["terminals"]["west"] != NAMES["west"])


def observation_term(bands: Record) -> str:
    west, east = [
        [
            row([row(track["lateral_mm"]), row(track["slope_per_mille"])])
            for track in bands[side]
        ]
        for side in NAMES
    ]
    return scene_term(west, east)


def verdict(world: str, answer: str) -> str:
    return " ∧ ".join(
        ("" if letter == answer else "¬ ") + f"Fits {world} {index}"
        for index, letter in enumerate(OPTIONS)
    )


def proof_text(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    tolerance_name = f"{PREFIX}_public_lateral_tolerance"
    output = [
        "open FoldedRailway",
        f"theorem {tolerance_name} : lateralToleranceMm = {LATERAL_TOLERANCE_MM} := by decide\n"
        f"#print axioms {tolerance_name}",
    ]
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
            "  unfold Admits WestSeen EastSeen TipSeen NamesSeen SpatialProofs.Interval.Contains\n"
            f"  decide\n#print axioms {prefix}_observes"
        )
        for index, letter in enumerate(OPTIONS):
            name = option_name(prefix, letter)
            method = evidence[variant]["verdict_guards"][letter]["method"]
            goal = ("" if letter == answer else "¬ ") + f"Fits w {index}"
            guards = "(by decide) (by decide)" if letter == answer else "(by decide)"
            output.append(
                f"theorem {name} (w : World) (seen : Admits {obs} w) : {goal} := by\n"
                f"  exact {method} seen {guards}\n#print axioms {name}"
            )
        joined = row([f"{option_name(prefix, letter)} w seen" for letter in OPTIONS])
        output.append(
            f"theorem {prefix}_source (w : World) (seen : Admits {obs} w) : "
            f"{verdict('w', answer)} := {joined}\n#print axioms {prefix}_source"
        )
    for missing in ("west", "east", "overview"):
        state_name = f"without_{missing}"
        world, obs = f"{PREFIX}_{state_name}", f"{PREFIX}_base_evidence"
        output.append(
            f"def {world} : World := {world_term(layout['worlds'][state_name])}"
        )
        checks = {"west": "WestSeen", "east": "EastSeen", "overview": "NamesSeen"}
        kept = " ∧ ".join(
            f"{claim} {obs} {world}" for key, claim in checks.items() if key != missing
        )
        name = f"{PREFIX}_omission_{missing}"
        output.append(
            f"theorem {name} : {kept} ∧ {verdict(world, LABELS[state_name])} := by\n"
            "  simp only [WestSeen, EastSeen, TipSeen, NamesSeen, SpatialProofs.Interval.Contains]\n"
            f"  decide\n#print axioms {name}"
        )
    world = f"{PREFIX}_base_world"
    for suffix, claim in {
        "kink_at_coincident_tips": f"Aligned (wordPair {world} 0).1.lateral (wordPair {world} 0).2.lateral ∧ ¬ Fits {world} 0",
        "spare_straight_ochre_line": "Aligned (-300) (-300) ∧ SmoothEnough 0 0",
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
