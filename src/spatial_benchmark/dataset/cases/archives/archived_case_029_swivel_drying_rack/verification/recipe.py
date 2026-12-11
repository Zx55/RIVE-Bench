"""Tie the before-and-after motion and the final wall row to the exact photographs."""

from math import hypot
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    CONTROLS,
    OPTIONS,
    PUBLIC,
    QUERY,
    SOURCE,
    geometry,
    peg,
    phase,
    state,
)

VERDICTS = {"base": "D", "twin": "B", "changed_after": "B", "reverse_stops": "B"}
HOOK_BANDS = {
    "A": [1051, 1091],
    "B": [-645, -605],
    "C": [-1072, -1032],
    "D": [621, 661],
}
PIXEL_GROUPS = {
    1: {
        "peg_cap": "Fixed coral peg",
        "pivot": "Oak hook rail and wall pivot",
        "wall_datum": "Oak hook rail and wall pivot",
    },
    2: {
        "peg_cap": "Fixed coral peg",
        "pivot": "Oak hook rail and wall pivot",
        "wall_datum": "Oak hook rail and wall pivot",
    },
    3: {
        "upper_catch": "upper parking catch",
        "lower_catch": "lower parking catch",
        **{f"hook_{k}": f"wall hook {k}" for k in OPTIONS},
    },
    4: {"spring_clip": "Loose coral spring clip"},
}


def labels(_world: Record) -> dict[str, str]:
    return {world: VERDICTS[world] for world in ("base", "twin")}


def check_geometry(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The photographs and drying-room layout must agree.")
    rows = {(row["variant"], row["view"]): row for row in world["captures"]}
    expected = {("base", n) for n in (*PUBLIC, *CONTROLS)} | {
        ("twin", n) for n in PUBLIC
    }
    if set(rows) != expected or len(rows) != len(world["captures"]):
        raise ValueError("The rack camera pool is incomplete.")
    for (variant, index), record in rows.items():
        info = record["findings"]
        role = index % 10
        population = state(variant, index)
        if (
            info["role"] != role
            or info["world"] != population
            or info["pose"] != phase(index)
            or info["device"] != "CPU"
            or info["peg_xyz_mm"]
            != [round(1000 * v) for v in peg(population, phase(index))]
            or info["parked_xyz_mm"]
            != [round(1000 * v) for v in peg(population, "park")]
            or info["visible_groups"] != PIXEL_GROUPS[role]
            or (role == 3 and info["front_peg_clipped"] is not True)
        ):
            raise ValueError(
                f"The visual role at {variant}/{index} disagrees with the rack."
            )
    fixed_matrix = rows["base", 1]["camera"]["matrix_world"]
    if any(
        row["camera"]["matrix_world"] != fixed_matrix
        for key, row in rows.items()
        if key[1] % 10 in (1, 2)
    ):
        raise ValueError("The two top photographs must register from the same camera.")

    fixture = layout["park_fixtures"]
    frame_limits = [
        fixture[k]
        for k in ("frame_max_lateral", "frame_max_radial", "frame_max_outer_radius")
    ]
    if hypot(*frame_limits[:2]) + frame_limits[2] >= fixture["receiver_min_abs_x"]:
        raise ValueError("A frame corner can hit the receiver before the tip.")
    peg_radii = [hypot(*w["socket"]) + 0.039 for w in layout["worlds"].values()]
    if max(peg_radii) >= fixture["receiver_min_abs_x"]:
        raise ValueError("A fixed peg can interfere with the catch.")
    if (
        abs(fixture["stop_face_y"] - layout["pivot_xy"][1] - fixture["tongue_radius"])
        > 1e-8
    ):
        raise ValueError(
            "The rack tongue engages away from the wall-parallel position."
        )
    if fixture["tongue_radial_end"] <= fixture["receiver_abs_x"]:
        raise ValueError("The tongue fails to reach the catch.")
    return [
        "The first two cameras are held at the same location and orientation in all photographed worlds.",
        "Evaluated foreground rays resolve the coral cap and wall axle in the two overhead captures. Both owner-specific wall catches and all four equal-row hooks are visible in the third photograph.",
        "The main peg lies beyond the near film plane in the catch photograph. The loose spring clip is a separate object.",
        "The racks rotate independently on separate levels. The radial bound excludes preemptive frame and peg interference with either catch. The y-facing catch stop engages its centered tongue at the wall-parallel position.",
    ]


def source(root: Path, layout: Record, world: Record) -> Record:
    evidence = read_json(root / "observations.json")
    if evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes()):
        raise ValueError("The rack observations belong to a different selection.")
    exact = {(row["variant"], row["view"]): row for row in world["captures"]}
    for variant, selected in original_images(root).items():
        if tuple(row["view"] for row in selected) != SOURCE:
            raise ValueError(
                "The paired motion and parked comparison must be supplied together."
            )
        seen = evidence["variants"][variant]
        for row in selected:
            view = row["view"]
            annotation = seen["views"][str(view)]
            capture = exact[variant, view]
            if (
                annotation["sha256"] != row["sha256"]
                or capture["sha256"] != row["sha256"]
            ):
                raise ValueError(
                    "The selected photograph differs from its landmark receipt."
                )
            for key, p in capture["findings"]["marks"].items():
                q = annotation["pixels"][key]
                if max(abs(a - b) for a, b in zip(p, q, strict=True)) > 6:
                    raise ValueError(f"Landmark {key} disagrees at {variant}/{view}.")
        data = seen["bands_mm"]
        before = exact[variant, 1]["findings"]["peg_xyz_mm"]
        after = exact[variant, 2]["findings"]["peg_xyz_mm"]
        measurements = {
            "before_x": before[0],
            "after_x": after[0],
            "radius_along": round(layout["pivot_xy"][1] * 1000) - before[1],
        }
        for key, value in measurements.items():
            lo, hi = data[key]
            if not lo <= value <= hi:
                raise ValueError(
                    f"Image interval {key} misses its physical projection."
                )
        front = exact[variant, 3]["findings"]["marks"]
        pivot_x = sum(front[f"hook_{k}"][0] for k in ("B", "D")) / 2
        read_parks = {
            arm: front[f"{arm}_catch"][0] > pivot_x for arm in ("upper", "lower")
        }
        if seen["park_right"] != read_parks:
            raise ValueError("The annotated catches have the wrong handedness.")
        if data["hook_x"] != HOOK_BANDS:
            raise ValueError("The photographed hook intervals must match the Lean row.")
        for key, h in layout["hooks"].items():
            lo, hi = data["hook_x"][key]
            if not lo <= round(h["x"] * 1000) <= hi:
                raise ValueError(
                    f"The annotated {key} hook has the wrong row position."
                )
    return evidence


def term(values: list[object]) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def as_bool(value: bool) -> str:
    return str(value).lower()


def proofs(layout: Record, answers: dict[str, str], _obs: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The release label must match the signed parked radius.")
    hooks = term([round(h["x"] * 1000) for h in layout["hooks"].values()])
    result = ["open SwivelRack", f"def rackHooks : Row := {hooks}"]
    for tag, outcome in VERDICTS.items():
        authored = layout["worlds"][state(tag, 1) if tag in ("base", "twin") else tag]
        park = authored.get("park", layout["park"])
        owner = as_bool(authored["owner"] == "upper")
        x, d = (round(v * 1000) for v in authored["socket"])
        code = term(
            [
                owner,
                x,
                d,
                as_bool(park["upper"] > 0),
                as_bool(park["lower"] > 0),
                "rackHooks",
            ]
        )
        world = f"rack_{tag}"
        result.append(f"def {world} : World := {code}")
        for i, letter in enumerate(OPTIONS):
            prop = f"Closest {world} {i}"
            if letter != outcome:
                prop = "¬ " + prop
            result.append(
                theorem(
                    f"{world}_exact_{letter.lower()}", prop, "by unfold Closest; decide"
                )
            )
        index = list(OPTIONS).index(outcome)
        result.append(
            theorem(
                f"{world}_gt",
                f"Closest {world} {index}",
                f"{world}_exact_{outcome.lower()}",
            )
        )
    result.extend(
        [
            theorem(
                "rack_only_second",
                "turnedX25 rack_base = turnedX25 rack_twin ∧ rack_base.upper ≠ rack_twin.upper",
            ),
            theorem(
                "rack_only_first",
                "rack_base.socketX = rack_changed_after.socketX ∧ rack_base.radiusAlong = rack_changed_after.radiusAlong ∧ rack_base.upper ≠ rack_changed_after.upper",
            ),
            theorem(
                "rack_only_top",
                "turnedX25 rack_base = turnedX25 rack_reverse_stops ∧ parkedX rack_base ≠ parkedX rack_reverse_stops",
            ),
            theorem(
                "rack_frame_reaches_no_other_stop",
                "(372:Int)*372 + 1025*1025 < (1112-18)*(1112-18)",
            ),
            theorem("rack_contact_at_parallel", "(-460:Int) + 13 = -447 ∧ 1161 < 1172"),
        ]
    )
    return result


def option_proofs(
    options: Record, answers: dict[str, str], evidence: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The four ordinal hook choices must stay in order.")
    result = []
    for variant, winner in answers.items():
        tag = f"rack_{variant}"
        bands = evidence["variants"][variant]["bands_mm"]
        parks = evidence["variants"][variant]["park_right"]
        support = term(
            [
                *(term(bands[key]) for key in ("before_x", "after_x", "radius_along")),
                as_bool(parks["upper"]),
                as_bool(parks["lower"]),
            ]
        )
        supplied = "fromLeft" if variant == "base" else "fromRight"
        equation = "sourceRight" if variant == "base" else "sourceLeft"
        choice = list(options).index(winner)
        result.extend(
            [
                f"def {tag}_readings : Evidence := {support}",
                theorem(f"{tag}_agrees", f"{tag}_readings = {supplied}", "by rfl"),
                theorem(
                    f"{tag}_seen",
                    f"Seen {tag}_readings {tag}",
                    "by unfold Seen Band.In; decide",
                ),
                theorem(
                    f"{tag}_source",
                    f"∀ w : World, Seen {tag}_readings w → Closest w {choice}",
                    f"by intro w h; exact {equation} w (by simpa [{tag}_agrees] using h)",
                ),
            ]
        )
        for i, key in enumerate(options):
            if i == choice:
                text, proof = f"Closest w {i}", f"{tag}_source"
            else:
                text = f"¬ Closest w {i}"
                proof = f"by intro w h; exact disjointClosest ({tag}_source w h) (by decide)"
            result.append(
                theorem(
                    option_name(tag, key),
                    f"∀ w : World, Seen {tag}_readings w → {text}",
                    proof,
                )
            )
    return result


RECIPE = Recipe(
    QUERY,
    "rack",
    source,
    proofs,
    check_geometry,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
