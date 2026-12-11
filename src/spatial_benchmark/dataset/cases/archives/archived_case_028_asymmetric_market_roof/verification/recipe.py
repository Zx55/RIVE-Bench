"""Bind the eave profiles, marked bays, and complete top-clearance proof."""

from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import CAPTURE_WORLDS, LABELS, OPTIONS, QUERY
from .measure import PIXEL_RADIUS, RATE_SCALE, measure


PREFIX = "market_roof"
RAIL = 862
WIDTH = 4800


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["case_worlds"][variant]] for variant in VARIANTS}


def overlaps(left: list[int], right: list[int]) -> bool:
    return left[0] < right[1] and right[0] < left[1]


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != world["authored_layout"] or world["case_worlds"] != CAPTURE_WORLDS:
        raise ValueError("The native shelter and verified case layout differ.")
    for variant in VARIANTS:
        state = layout["worlds"][CAPTURE_WORLDS[variant]]
        evaluated = world["evaluated_geometry"][variant]
        bounds = evaluated["bounds_mm"]
        for side in ("left", "right"):
            intercept, slope = state[side]
            vertices = evaluated["roof_vertices_um"][f"{side.title()} slope"]
            for index in (0, 1, 4, 5):
                x, y, z = vertices[index]
                if abs(z - (1000 * intercept + slope * x / 1000)) > 3:
                    raise ValueError(
                        f"A mesh vertex leaves the {side} underside plane."
                    )
                if y not in (layout["front_roof_y"] * 1000, layout["ridge_y"] * 1000):
                    raise ValueError(
                        "The share of roof above the entire parking depth is incomplete."
                    )
        if bounds["Fixed knee rail"][2][1] != RAIL:
            raise ValueError("The visible shared vertical datum moved.")

        tops = [
            box[2][1]
            for name, box in bounds.items()
            if name.startswith("Rack full top board")
        ]
        markers = [
            round(sum(box[0]) / 2)
            for name, box in bounds.items()
            if name.startswith("Painted bay long side")
        ]
        target = list(state["racks"].values())
        if tops != [item["height"] for item in target] or markers != [
            edge for item in target for edge in item["x"]
        ]:
            raise ValueError(
                "The source rack heights or painted bay widths differ from the checked geometry."
            )

        prefixes = (
            "Continuous eave upright",
            "Indexed knee-rail upright",
            "Fixed knee rail",
            "Low paving curb",
            "Centered decorative façade",
            "Clutter stored yard",
        )
        for name, (x, y, _) in bounds.items():
            if (
                name.startswith(prefixes)
                and overlaps(y, layout["feet_y"])
                and any(overlaps(x, item["x"]) for item in target)
            ):
                raise ValueError(
                    f"An extraneous support or prop intrudes on a rack footprint: {name}."
                )
    return [
        "Both roof meshes match their projected underside planes throughout the full parking depth.",
        "The support-post reference, shared knee rail, top board heights, and marked bay widths match the authored frame.",
        "All structural uprights, knee rail, façade and nearby ordinary market props clear every parking footprint in plan.",
    ]


def plane_terms(state: Record) -> tuple[list[int], list[int]]:
    first, rise = state["left"]
    last, fall = state["right"]
    return [first - RAIL, 12 * rise], [
        round(last + fall * WIDTH / 1000) - RAIL,
        -12 * fall,
    ]


def verdict_bands(bands: Record, answer: str) -> Record:
    outcomes = {}
    left, right = bands["left"], bands["right"]
    for letter, site in bands["racks"].items():
        lower, upper = site["height_mm"]
        x, y = site["left_mm"], site["right_mm"]
        rise = [
            RATE_SCALE * left["intercept_mm"][i] + left["rate_num"][i] * x[i]
            for i in (0, 1)
        ]
        fall = [
            RATE_SCALE * right["intercept_mm"][i]
            + right["rate_num"][i] * (WIDTH - y[1 - i])
            for i in (0, 1)
        ]
        if letter == answer:
            margin = min(rise[0], fall[0]) - RATE_SCALE * upper
            method = "fitsFromBounds"
        elif rise[1] < fall[1]:
            margin = RATE_SCALE * lower - rise[1]
            method = "rejectOnLeft"
        else:
            margin = RATE_SCALE * lower - fall[1]
            method = "rejectOnRight"
        if margin <= 0:
            raise ValueError(
                f"The two measured planes leave the footprint of {letter} unresolved."
            )
        outcomes[letter] = {
            "method": method,
            "margin_mm": round(margin / RATE_SCALE, 3),
        }
    return outcomes


def source(root: Path, layout: Record, world: Record) -> Record:
    marks = read_json(root / "private/observations.json")
    images = original_images(root)
    by_view = {
        (row["variant"], row["view"]): row["sha256"] for row in world["captures"]
    }
    recorded = {}
    for variant in VARIANTS:
        if [row["view"] for row in images[variant]] != [1, 4, 5]:
            raise ValueError(
                "The selected images must contain the roof section, rack heights and floor outlines."
            )
        observed = marks[variant]
        for row in images[variant]:
            if (
                row["sha256"] != observed["image_sha256"][str(row["view"])]
                or row["sha256"] != by_view[variant, row["view"]]
            ):
                raise ValueError(
                    "An observation mark belongs to a different camera capture."
                )

        bands = measure(observed)
        state = layout["worlds"][CAPTURE_WORLDS[variant]]
        actual = list(plane_terms(state))
        paired = [
            (bands[side]["intercept_mm"], values[0])
            for side, values in zip(("left", "right"), actual, strict=True)
        ]
        paired.extend(
            (bands[side]["rate_num"], values[1])
            for side, values in zip(("left", "right"), actual, strict=True)
        )
        for letter, rack in state["racks"].items():
            paired.extend(
                (bands["racks"][letter][key], value)
                for key, value in zip(
                    ("left_mm", "right_mm", "height_mm"),
                    (*rack["x"], rack["height"] - RAIL),
                    strict=True,
                )
            )
        if any(not interval[0] <= value <= interval[1] for interval, value in paired):
            raise ValueError(
                "An evaluated height, footprint or slope leaves its marked source interval."
            )
        recorded[variant] = {
            "marks": observed,
            "bands": bands,
            "clearance_guards": verdict_bands(bands, state["answer"]),
        }

    return recorded | {
        "model": (
            "The public level orthographic views preserve heights at all depths. "
            "The same marked eave posts define a common length unit in the two elevations "
            "and floor plan. The knee rail sets zero height in both elevations. "
            f"Every RGB mark allows ±{PIXEL_RADIUS:g} native pixels. The rectangular top "
            "clears if its left edge fits below the rising plane and its right edge below "
            "the falling plane."
        ),
    }


def row(values: list) -> str:
    return "⟨" + ", ".join(str(value) for value in values) + "⟩"


def by_site(values: list[str]) -> str:
    return (
        "fun k => "
        + " ".join(
            f"if k = {index} then {value} else"
            for index, value in enumerate(values[:-1])
        )
        + " "
        + values[-1]
    )


def world_term(state: Record) -> str:
    left, right = plane_terms(state)
    stands = by_site(
        [row([*item["x"], item["height"] - RAIL]) for item in state["racks"].values()]
    )
    return row([row(left), row(right), stands])


def observation_term(bands: Record) -> str:
    planes = [
        row([row(bands[side]["intercept_mm"]), row(bands[side]["rate_num"])])
        for side in ("left", "right")
    ]
    stands = by_site(
        [
            row([row(item[key]) for key in ("left_mm", "right_mm", "height_mm")])
            for item in bands["racks"].values()
        ]
    )
    return row([*planes, stands])


def verdict(world: str, answer: str) -> str:
    return " ∧ ".join(
        ("" if letter == answer else "¬ ") + f"Fits {world} {index}"
        for index, letter in enumerate(OPTIONS)
    )


def proof_text(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    output = ["open MarketRoof"]
    for variant in VARIANTS:
        prefix = f"{PREFIX}_{variant}"
        world, obs = f"{prefix}_world", f"{prefix}_evidence"
        output.append(
            f"def {world} : World := {world_term(layout['worlds'][CAPTURE_WORLDS[variant]])}"
        )
        output.append(
            f"def {obs} : Observation := {observation_term(evidence[variant]['bands'])}"
        )
        output.append(
            f"theorem {prefix}_gt : {verdict(world, answers[variant])} := by decide\n#print axioms {prefix}_gt"
        )
        output.append(
            f"theorem {prefix}_observes : Admits {obs} {world} := by\n  unfold Admits PlaneSeen HeightsSeen PlacementsSeen Interval.Contains\n  decide\n#print axioms {prefix}_observes"
        )
        for index, letter in enumerate(OPTIONS):
            proof = option_name(prefix, letter)
            method = evidence[variant]["clearance_guards"][letter]["method"]
            positive = letter == answers[variant]
            condition = "" if positive else "¬ "
            guards = "(by decide) (by decide)" + (" (by decide)" if positive else "")
            output.append(
                f"theorem {proof} (w : World) (seen : Admits {obs} w) : {condition}Fits w {index} := by\n  exact {method} seen {guards}\n#print axioms {proof}"
            )
        joined = row([f"{option_name(prefix, letter)} w seen" for letter in OPTIONS])
        output.append(
            f"theorem {prefix}_source (w : World) (seen : Admits {obs} w) : {verdict('w', answers[variant])} := {joined}\n#print axioms {prefix}_source"
        )
        selected = tuple(OPTIONS).index(answers[variant])
        name = f"{prefix}_full_top"
        output.append(
            f"theorem {name} (w : World) (seen : Admits {obs} w) (x : Int)\n"
            f"    (left : (w.rack {selected}).left ≤ x) (right : x ≤ (w.rack {selected}).right) :\n"
            f"    12000 * (w.rack {selected}).height < riseAt w x ∧ 12000 * (w.rack {selected}).height < fallAt w x := by\n"
            f"  have signs : slopePositive {obs} {selected} := by decide\n"
            f"  exact fullTop ({option_name(prefix, answers[variant])} w seen)\n"
            f"    (Int.le_trans signs.1 seen.1.2.1) (Int.le_trans signs.2.1 seen.2.1.2.1) left right\n"
            f"#print axioms {name}"
        )

    for missing in ("roof", "heights", "floor"):
        stage = f"without_{missing}"
        world = f"{PREFIX}_without_{missing}"
        obs = f"{PREFIX}_base_evidence"
        output.append(f"def {world} : World := {world_term(layout['worlds'][stage])}")
        obligations = {
            "roof": f"PlaneSeen {obs}.rising {world}.rising ∧ PlaneSeen {obs}.falling {world}.falling",
            "heights": f"HeightsSeen {obs} {world}",
            "floor": f"PlacementsSeen {obs} {world}",
        }
        shared = " ∧ ".join(
            claim for key, claim in obligations.items() if key != missing
        )
        name = f"{PREFIX}_omission_{missing}"
        output.append(
            f"theorem {name} : {shared} ∧ {verdict(world, LABELS[stage])} := by\n  simp only [PlaneSeen, HeightsSeen, PlacementsSeen, Interval.Contains]\n  decide\n#print axioms {name}"
        )

    blue_center = sum(layout["worlds"]["base"]["racks"]["C"]["x"]) // 2
    output.append(
        f"theorem {PREFIX}_blue_center_passes :\n    12000 * ({PREFIX}_base_world.rack 2).height < riseAt {PREFIX}_base_world {blue_center} ∧\n    12000 * ({PREFIX}_base_world.rack 2).height < fallAt {PREFIX}_base_world {blue_center} ∧ ¬ Fits {PREFIX}_base_world 2 := by\n  decide\n#print axioms {PREFIX}_blue_center_passes"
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
