"""Bind screw/slot geometry and the simultaneous release proof to the exact photos."""

from math import hypot
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    BASE,
    BRACKET_DROP,
    CAMERAS,
    CAPTURE_WORLDS,
    HEAD_RADIUS,
    HOLE_RADIUS,
    INNER,
    LABELS,
    OPTIONS,
    QUERY,
    SCREW_X,
    SHANK_RADIUS,
    SHELF_DEPTH,
    SHELF_WIDTH,
    SIDE_STOP,
    SLOT_HALF_HEIGHT,
    TAIL,
)
from .measure import measure

PREFIX = "keyhole_shelves"
ROLES = {1: "overview", 2: "left", 4: "right"}
INNER_SOURCE = 18
OUTER_SOURCE = 27
LEVELS = tuple(round(1000 * shelf.top) for shelf in BASE)


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["case_worlds"][variant]] for variant in VARIANTS}


def midpoint(a: list[int]) -> float:
    return sum(a) / 2


def micrometers(v: float) -> int:
    return round(1_000_000 * v)


def overlap(a: list[int], b: list[int]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def check_plate(record, side: int, top: int, travel: int, shift: int) -> None:
    key = f"{top} {side:+d}"
    plate = record[f"Mounted through-slotted steel bracket {key}"]
    head = record[f"Large retaining head {key}"]["bounds_um"]
    shank = record[f"Fixed screw shank {key}"]["bounds_um"]
    shoulder = record[f"Bracket shoulder to underside {key}"]["bounds_um"]
    shelf = record[f"Level ceramic display shelf {top}"]["bounds_um"]
    x_head, z_head = micrometers(side * SCREW_X), top * 1000 - micrometers(BRACKET_DROP)
    x_hole = x_head + shift - travel * 1000
    expected_tail = x_head + shift + micrometers(TAIL if travel > 0 else -TAIL)
    verts = plate["vertices_um"]
    observed_round = [
        v
        for v in verts
        if abs(hypot(v[0] - x_hole, v[2] - z_head) - micrometers(HOLE_RADIUS)) < 35
    ]
    if len(observed_round) < 120:
        raise ValueError(f"The actual round opening leaves its modeled circle: {key}.")
    tail = [v for v in verts if abs(v[0] - expected_tail) <= 2]
    if len(tail) < 4 or any(
        abs(abs(v[2] - z_head) - micrometers(SLOT_HALF_HEIGHT)) > 2 for v in tail
    ):
        raise ValueError("The narrow slot tail does not match its geometric clearance.")
    for motor, radius in ((head, HEAD_RADIUS), (shank, SHANK_RADIUS)):
        for axis, center in ((0, x_head), (2, z_head)):
            if (
                abs(midpoint(motor[axis]) - center) > 2
                or abs(motor[axis][1] - center - micrometers(radius)) > 2
            ):
                raise ValueError(
                    "A fixed retaining head or shank differs from its measured cylinder."
                )
    if head[1][1] >= plate["bounds_um"][1][0] or not overlap(
        shank[1], plate["bounds_um"][1]
    ):
        raise ValueError("The plate cannot slide freely behind the screw head.")
    if not overlap(shoulder[2], plate["bounds_um"][2]) or not overlap(
        shoulder[2], shelf[2]
    ):
        raise ValueError("A slotted plate does not move with its shelf.")
    if plate["bounds_um"][0][0] < shelf[0][0] or plate["bounds_um"][0][1] > shelf[0][1]:
        raise ValueError("A bracket reaches a lateral stop before its shelf edge.")

    if shift == 0:
        for role in ("overview", "fascia"):
            eye, look, _, _ = CAMERAS[role]
            rise = (eye[2] - look[2]) / (look[1] - eye[1])
            if not all(
                shelf[1][0] < y - (shelf[2][0] - z) / rise < shelf[1][1]
                for _, y, z in verts
            ):
                raise ValueError(
                    "A rear slot could be directly visible in the upper photos."
                )


def check_geometry(layout: Record, world: Record) -> list[str]:
    if world["authored_layout"] != layout or world["case_worlds"] != CAPTURE_WORLDS:
        raise ValueError(
            "The case layout and evaluated native shelf configuration differ."
        )
    if not (SHANK_RADIUS < SLOT_HALF_HEIGHT < HEAD_RADIUS < HOLE_RADIUS):
        raise ValueError(
            "The plate does not distinguish a movable shank from its larger head."
        )
    for variant in VARIANTS:
        scene = world["evaluated_geometry"][variant]
        state = layout["worlds"][CAPTURE_WORLDS[variant]]
        order = state["row_order"]
        target = OPTIONS[state["answer"]]
        approved = state["travel_mm"][state["answer"]]
        shift = round(sum(approved) * 1000 / 2)
        for pose in ("mounted", "shifted"):
            measured = scene[pose]
            post_edges = [
                measured[f"Fixed signed pilaster and shelf travel stop {s:+d}"][
                    "bounds_um"
                ][0][i]
                for s, i in ((-1, 1), (1, 0))
            ]
            stop_x = micrometers(SHELF_WIDTH / 2 + SIDE_STOP)
            if max(abs(post_edges[0] + stop_x), abs(post_edges[1] - stop_x)) > 2:
                raise ValueError(
                    "A wall stop disagrees with the measured signed slide range."
                )
            for row, top in enumerate(LEVELS):
                name = order[row]
                key = next(letter for letter in OPTIONS if OPTIONS[letter] == name)
                motion = shift if pose == "shifted" and name == target else 0
                for side, travel in zip((-1, 1), state["travel_mm"][key], strict=True):
                    check_plate(measured, side, top, travel, motion)
                shelf = measured[f"Level ceramic display shelf {top}"]["bounds_um"]
                if abs(midpoint(shelf[0]) - motion) > 2:
                    raise ValueError(
                        "The full reference shelf did not follow its checked translation."
                    )
                for part, fixture in measured.items():
                    if not part.startswith(
                        ("Clutter displayed ceramic", "Clutter folded shop cloth")
                    ):
                        continue
                    part_top = int(part.split()[-1].split(".")[0])
                    if part_top != top:
                        continue
                    bounds = fixture["bounds_um"]
                    if bounds[0][0] <= shelf[0][0] or bounds[0][1] >= shelf[0][1]:
                        raise ValueError(
                            "A displayed item hits a lateral stop before its shelf edge."
                        )
                    if bounds[1][0] <= micrometers(-SHELF_DEPTH) or bounds[1][1] >= 0:
                        raise ValueError("A displayed item extends off its shelf.")
                    if row > 0 and bounds[2][1] >= (
                        LEVELS[row - 1] * 1000 - micrometers(BRACKET_DROP + 0.157 / 2)
                    ):
                        raise ValueError(
                            "A displayed item reaches another shelf's bracket during the slide."
                        )
            carton = measured["Clutter folded kraft carton on shop floor"]["bounds_um"]
            if carton[2][1] >= LEVELS[-1] * 1000 - micrometers(
                BRACKET_DROP + 0.157 / 2
            ):
                raise ValueError(
                    "The floor carton obstructs a shelf during withdrawal."
                )
        if not (0 < shift < micrometers(SIDE_STOP)) or any(
            abs(shift - d * 1000) >= micrometers(INNER) for d in approved
        ):
            raise ValueError(
                "The private demonstration shift fails its two full head openings."
            )
    return [
        "All eight structural brackets contain the observed circular apertures and narrowed tracks. The actual screw shanks fit the tracks and the retaining heads remain outside the bracket faces.",
        "Both colored pilasters enforce the signed side travel. Each shelf, attached bracket, and ceramic load clears both adjacent rows and the applicable stop on its accepted slide.",
        "The high overview and fascia crop are eclipsed from the rear keyholes by the same solid shelf boards.",
    ]


def verdict_guards(bands: Record, answer: str) -> Record:
    result = {}
    for letter, (left, right) in bands["travel_mm"].items():
        if letter == answer:
            low = max(0, left[1] - INNER_SOURCE, right[1] - INNER_SOURCE)
            high = min(202, left[0] + INNER_SOURCE, right[0] + INNER_SOURCE)
            if low >= high:
                raise ValueError(
                    "No robust common travel remains in the selected release window."
                )
            result[letter] = {
                "window": [low, high],
                "witness": (low + high) // 2,
                "width_mm": high - low,
            }
        else:
            gap = max(left[0] - right[1], right[0] - left[1]) - 2 * OUTER_SOURCE
            if gap <= 0:
                raise ValueError(
                    f"The wider measured release windows could meet at {letter}."
                )
            result[letter] = {"necessary_gap_mm": gap}
    return result


def size_guards(sizes: Record) -> None:
    for marks in sizes.values():
        h, r, n = (
            marks[key] for key in ("head_radius", "opening_radius", "slot_half_height")
        )
        inner = r[0] - h[1]
        if n[1] >= 15 or hypot(13, 15) >= h[0]:
            raise ValueError(
                "The retaining head exclusion witness left its visible outline."
            )
        if inner < INNER_SOURCE or hypot(OUTER_SOURCE + 13, 15) <= r[1]:
            raise ValueError(
                "The conservative release allowances exceed the measured hardware margins."
            )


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
                "The selected images must carry the nameplates and both slotted sides."
            )
        for row in images[variant]:
            index, digest = row["view"], row["sha256"]
            if (
                digest != observed["image_sha256"][str(index)]
                or digest != bindings[variant, index]
            ):
                raise ValueError(
                    "An observation mark belongs to a different source photograph."
                )
        if observed["overview"]["row_names_top_to_bottom"] != state["row_order"]:
            raise ValueError("The shop names cannot be matched to both bracket rows.")
        bands = measure(observed)
        size_guards(bands["hardware_mm"])
        for letter, values in state["travel_mm"].items():
            if any(
                not lo <= actual <= hi
                for (lo, hi), actual in zip(
                    bands["travel_mm"][letter], values, strict=True
                )
            ):
                raise ValueError(
                    "An evaluated bracket offset has left the measured source interval."
                )
        result[variant] = {
            "marks": observed,
            "bands": bands,
            "verdict_guards": verdict_guards(bands, state["answer"]),
        }
    return result | {
        "model": "The two detail photos face the same wall. The colored pilasters and horizontal courses sign the paired axes. Fixed rivet spacings set the local scale and the visible screw and hole centers each carry ±1.25 pixel uncertainty. The shared radius marks carry ±0.42 pixel. Even with those errors, a center offset at most 18 mm guarantees full passage through the opening, while any passing offset must be less than 27 mm because the head extends past both narrow lips. The overview registers bracket rows to shelf names and verifies signed travel. While the selected shelf slides, each shank stays wholly inside either its straight neck or the round opening until the two heads can pass."
    }


def row(items: list) -> str:
    return "⟨" + ", ".join(str(item) for item in items) + "⟩"


def by_shelf(items: list[str]) -> str:
    cases = [f"if k = {index} then {v} else" for index, v in enumerate(items[:-1])]
    return row(["fun k => " + " ".join([*cases, items[-1]])])


def world_term(state: Record) -> str:
    return by_shelf([row(state["travel_mm"][letter]) for letter in OPTIONS])


def observation_term(evidence: Record) -> str:
    return by_shelf(
        [row([row(b) for b in evidence["travel_mm"][letter]]) for letter in OPTIONS]
    )


def selected(name: str, index: int, yes: bool) -> str:
    return f"CanWithin {name} {index} 18" if yes else f"¬ CanWithin {name} {index} 27"


def verdict(name: str, letter: str) -> str:
    return " ∧ ".join(selected(name, i, k == letter) for i, k in enumerate(OPTIONS))


def proof_text(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    output = ["open KeyholeShelves"]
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
            "  unfold Admits WestSeen EastSeen SpatialProofs.Interval.Contains\n"
            f"  decide\n#print axioms {prefix}_observes"
        )
        witness = evidence[variant]["verdict_guards"][answer]["witness"]
        for index, letter in enumerate(OPTIONS):
            name = option_name(prefix, letter)
            conclusion = selected("w", index, letter == answer)
            proof = (
                f"fitFromBounds (s := {witness}) seen (by decide)"
                if letter == answer
                else "disjointFromBounds seen (by decide)"
            )
            output.append(
                f"theorem {name} (w : World) (seen : Admits {obs} w) : {conclusion} := by\n"
                f"  exact {proof}\n#print axioms {name}"
            )
        conjunction = row([f"{option_name(prefix, k)} w seen" for k in OPTIONS])
        output.append(
            f"theorem {prefix}_source (w : World) (seen : Admits {obs} w) : "
            f"{verdict('w', answer)} := {conjunction}\n#print axioms {prefix}_source"
        )
        index = tuple(OPTIONS).index(answer)
        name = f"{prefix}_whole_slide"
        output.append(
            f"theorem {name} (w : World) (seen : Admits {obs} w) (p : Int)\n"
            f"    (start : 0 ≤ p) (finish : p ≤ {witness}) : MovementFree w {index} p := by\n"
            f"  exact wholeSlide (photographedWindow (k := {index}) seen (by decide)) start finish\n"
            f"#print axioms {name}"
        )
    i = f"{PREFIX}_base_evidence"
    for missing, kept in (
        ("left", "EastSeen"),
        ("right", "WestSeen"),
        ("overview", "RetainedPhysicalRows"),
    ):
        stage = f"without_{missing}"
        w = f"{PREFIX}_{stage}"
        output.append(f"def {w} : World := {world_term(layout['worlds'][stage])}")
        common = f"{kept} {i} {w} ∧ " if kept else ""
        name = f"{PREFIX}_omission_{missing}"
        output.append(
            f"theorem {name} : {common}{verdict(w, LABELS[stage])} := by\n"
            "  simp only [WestSeen, EastSeen, RetainedPhysicalRows, SpatialProofs.Interval.Contains]\n"
            f"  decide\n#print axioms {name}"
        )
    w = f"{PREFIX}_base_world"
    for suffix, claim in {
        "same_direction_trap": f"0 < ({w}.shelf 0).west ∧ 0 < ({w}.shelf 0).east ∧ ¬ CanWithin {w} 0 27 ∧ 0 < ({w}.shelf 3).west ∧ 0 < ({w}.shelf 3).east ∧ ¬ CanWithin {w} 3 27",
        "fascia_ghost_release": f"At ⟨fun _ => ⟨122, 122⟩⟩ 0 122 18 ∧ ¬ CanWithin {w} 0 27",
    }.items():
        name = f"{PREFIX}_{suffix}"
        output.append(
            f"theorem {name} : {claim} := by unfold At; decide\n#print axioms {name}"
            if suffix.endswith("release")
            else f"theorem {name} : {claim} := by decide\n#print axioms {name}"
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
