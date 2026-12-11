"""Bind continuous route witnesses and the source evidence they require."""

import json
from fractions import Fraction
from math import ceil, isqrt
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_005_service_corridor.case import CASE
from spatial_benchmark.dataset.cases.case_005_service_corridor.clearance import (
    OPTION_PAIRS,
    check_world,
)
from spatial_benchmark.dataset.cases.case_005_service_corridor.verification.measure import (
    measurements,
)
from spatial_benchmark.dataset.cases.case_005_service_corridor.verification.footprints import (
    footprints,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import interval, millimetres, theorem


def labels(world: Record) -> dict[str, str]:
    return {variant: world["route_verdicts"][variant]["answer"] for variant in VARIANTS}


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != world["authored_layout"]:
        raise ValueError("The corridor scene differs from the renderer layout.")
    derived = check_world(geometry, world["background_props_added"])
    if json.loads(json.dumps(derived)) != world["route_verdicts"]:
        raise ValueError("The route witnesses differ from the renderer receipt.")
    return [
        "same authored and rendered layout",
        "continuous sweeps and compulsory cuts",
    ]


def source(root: Path, geometry: Record, world: Record) -> Record:
    if read_json(root / "inputs.json")["question"] != CASE.question:
        raise ValueError("The question differs from the checked movement rule.")
    observed = measurements(root)
    ids, signatures = {}, {}
    originals = original_images(root)
    for variant, records in originals.items():
        ids[variant] = [image["view"] for image in records]
        signatures[variant] = []
        for record in records:
            with Image.open(root / record["path"]) as image:
                rgb = image.convert("RGB")
                signatures[variant].append(
                    sha(f"{rgb.width}x{rgb.height}:".encode() + rgb.tobytes())
                )

    annotation = root / "observations.json"
    bindings = read_json(annotation).get("bindings", {}) if annotation.is_file() else {}
    widths = observed["measurements"]
    bounds = {}
    for variant, binding in bindings.items():
        by_id = {record["view"]: record["sha256"] for record in originals[variant]}
        if not {1, 2, 5, 6} <= by_id.keys():
            continue
        if (
            binding["badge_image_sha256"] != by_id[1]
            or binding["footprint_image_sha256"] != by_id[2]
        ):
            raise ValueError(
                "Badge binding does not match the selected original views."
            )
        if binding["badges"] != geometry["badges"][variant]:
            raise ValueError(
                "The visual badge binding disagrees with the rendered world."
            )
        sources = binding["badges"] | {room: room for room in ("kitchen", "copy")}
        rows = {
            key: widths.get(f"{variant}_{name}", {}) for key, name in sources.items()
        }
        if any(row.get("status") != "bounded" for row in rows.values()):
            continue
        for key, row in rows.items():
            expected_view = {"kitchen": 5, "copy": 6}.get(key, 2)
            if row["sha256"] != by_id[expected_view]:
                raise ValueError("A width observation refers to another view.")
        bands = {key: row["band"] for key, row in rows.items()}
        journeys = world["route_verdicts"][variant]["journeys"]
        actual = {badge: journey["width_mm"] for badge, journey in journeys.items()}
        actual |= {
            branch: next(iter(journeys.values()))["routes"][branch]["gates"][
                f"{branch}-clearance"
            ]
            for branch in ("kitchen", "copy")
        }
        tile = Fraction(str(geometry["tile_spacing"]))
        if any(
            not band[0] <= Fraction(actual[key]) / tile <= band[1]
            for key, band in bands.items()
        ):
            raise ValueError("A source width band excludes the authored width.")
        bounds[variant] = bands

    tile_mm = millimetres(geometry["tile_spacing"])
    photo_file = root / "footprints.json"
    approved = read_json(photo_file) if photo_file.is_file() else {}
    routes = approved.get("routes", {}) if approved.get("reviewed") else {}
    if routes:
        base_images = {row["view"]: row["sha256"] for row in originals["base"]}
        parking = widths.get("base_parking_length", {})
        if parking.get("status") != "bounded" or parking["sha256"] != base_images.get(
            10
        ):
            raise ValueError(
                "The parked cart length needs the selected floor-bar view."
            )
        first_bar, second_bar = map(millimetres, geometry["parking_bars"])
        bar_spacing = second_bar - first_bar
        low, high = (Fraction(value * tile_mm, 1000) for value in parking["band"])
        if not low <= bar_spacing <= high:
            raise ValueError(
                "The source interval excludes the rendered floor-bar spacing."
            )

        for name, route in routes.items():
            badge, branch = name.split("_")
            witness = world["route_verdicts"]["base"]["journeys"][badge]["routes"][
                branch
            ]
            if route["path_mm"] != witness["path"]:
                raise ValueError(
                    f"The source route {name} must trace the declared doors."
                )
            registration = route["registration_review"]
            if set(registration) != set(witness["gates"]):
                raise ValueError(f"The source route {name} needs each door registered.")
            for door, record in registration.items():
                if not record["review"].strip() or not record["views"]:
                    raise ValueError(f"Missing photo registration review for {door}.")
                if any(
                    base_images.get(int(i)) != digest
                    for i, digest in record["views"].items()
                ):
                    raise ValueError(
                        f"The registration of {door} refers to a different original."
                    )

    return observed | {
        "view_ids": ids,
        "view_rgb_signatures": signatures,
        "gate_bands": bounds,
        "tile_mm": tile_mm,
        "photo_footprints": footprints(root, originals["base"], tile_mm),
        "route_support": routes,
        "dressed": world["background_props_added"],
    }


def local_gate_proofs(prefix: str, bands: Record) -> list[str]:
    result = []
    for letter, (badge, branch) in OPTION_PAIRS.items():
        cart = bands[badge]
        gate = bands[branch]
        if cart[1] < gate[0]:
            smaller, larger = ("cart", cart), ("gate", gate)
        elif gate[1] < cart[0]:
            smaller, larger = ("gate", gate), ("cart", cart)
        else:
            continue
        x, lo = smaller
        y, hi = larger
        name = f"{prefix}_local_gate_{letter.lower()}"
        result.append(
            f"theorem {name} (cart gate : Int) "
            f"(hlo : ({interval(lo)} : Interval).Contains {x}) "
            f"(hhi : ({interval(hi)} : Interval).Contains {y}) : {x} < {y} := "
            f"strictlySeparated hlo hhi (by decide)\n#print axioms {name}"
        )
    return result


def world_term(cart: Record) -> str:
    obstacles = ", ".join(
        f"⟨{x0}, {y0}, {x1}, {y1}⟩" for x0, y0, x1, y1 in cart["obstacles"]
    )
    routes = []
    for branch in ("copy", "kitchen"):
        route = cart["routes"][branch]
        gate = route["gates"][route["gate"]]
        points = ", ".join(f"⟨{x}, {y}⟩" for x, y in route["path"])
        routes.append(f"⟨{gate}, [{points}]⟩")
    width, length, radius = (
        cart[name] for name in ("width_mm", "length_mm", "radius_mm")
    )
    return f"⟨{width}, {length}, {radius}, [{obstacles}], {', '.join(routes)}⟩"


def local_turn_proofs(observed: Record) -> list[str]:
    length = observed["measurements"].get("base_parking_length", {})
    widths = observed["gate_bands"].get("base")
    if not widths or length.get("status") != "bounded":
        return []

    mm = observed["tile_mm"]
    width_upper = ceil(
        Fraction(max(widths[color][1] for color in ("yellow", "blue")) * mm, 1000)
    )
    length_upper = ceil(Fraction(length["band"][1] * mm, 1000))
    squared = width_upper**2 + length_upper**2
    radius = (isqrt(squared - 1) + 2) // 2

    result = []
    for name, patch in observed["photo_footprints"].items():
        if not patch["turn_center_mm"]:
            continue
        x, y = patch["turn_center_mm"]
        left, bottom, right, top = patch["rectangle_mm"]
        if not (
            left <= x - radius <= x + radius <= right
            and bottom <= y - radius <= y + radius <= top
        ):
            continue
        prefix = f"corridor_source_turn_{name}"
        center = f"⟨{x}, {y}⟩"
        region = f"⟨{left}, {bottom}, {right}, {top}⟩"
        result.extend(
            [
                theorem(
                    f"{prefix}_diameter",
                    f"4 * ({radius} : Int) * {radius} ≥ {width_upper} ^ 2 + {length_upper} ^ 2",
                ),
                theorem(f"{prefix}_fits", f"inside (turn {center} {radius}) {region}"),
                f"theorem {prefix}_clear (obstacle : Rect) (seenClear : separates {region} obstacle = true) :\n"
                f"    separates (turn {center} {radius}) obstacle = true :=\n"
                f"  smallerFootprintClear {prefix}_fits seenClear\n#print axioms {prefix}_clear",
            ]
        )
    return result


def rectangle_term(rectangle: list[int]) -> str:
    return "⟨" + ", ".join(str(edge) for edge in rectangle) + "⟩"


def full_source_proofs(answers: dict[str, str], observed: Record) -> list[str]:
    # Only the independently reviewed registered routes enter this source theorem.
    support = observed["route_support"]
    widths = observed["gate_bands"].get("base")
    length = observed["measurements"].get("base_parking_length", {})
    if not support or not widths or length.get("status") != "bounded":
        return []

    tile_mm = observed["tile_mm"]
    upper_length = ceil(Fraction(length["band"][1] * tile_mm, 1000))
    patches = observed["photo_footprints"]
    claims = []
    rows = []
    names = []
    for letter, (badge, branch) in OPTION_PAIRS.items():
        name = option_name("corridor_base", letter)
        if letter in answers["base"]:
            route = support.get(f"{badge}_{branch}")
            if not route:
                return []
            width_upper, length_upper, radius_upper = (
                route[key]
                for key in ("width_upper_mm", "length_upper_mm", "radius_upper_mm")
            )
            upper_width = ceil(Fraction(widths[badge][1] * tile_mm, 1000))
            if width_upper < upper_width or length_upper < upper_length:
                return []
            path = ", ".join(f"⟨{x}, {y}⟩" for x, y in route["path_mm"])
            rectangles = []
            for group in route["sweeps"]:
                if any(
                    patch_id not in patches
                    or patches[patch_id]["vacated_by"] not in (None, badge)
                    for patch_id in group["patch_ids"]
                ):
                    return []
                rectangles.append(
                    "["
                    + ", ".join(
                        rectangle_term(patches[pid]["rectangle_mm"])
                        for pid in group["patch_ids"]
                    )
                    + "]"
                )
            regions = "[" + ", ".join(rectangles) + "]"
            claim = (
                f"coveredPath {width_upper} {length_upper} {radius_upper} "
                f"[{path}] {regions} = true"
            )
        else:
            gate = widths[branch]
            cart = widths[badge]
            if gate[1] >= cart[0]:
                return []
            claim = f"({gate[1]} : Int) < {cart[0]}"
        rows.append(theorem(name, claim))
        claims.append(claim)
        names.append(name)

    result = " ∧ ".join(f"({claim})" for claim in claims)
    return rows + [theorem("corridor_base_source", result, f"⟨{', '.join(names)}⟩")]


def world_proofs(
    layout: Record, answers: dict[str, str], observed: Record
) -> list[str]:
    result = ["set_option maxHeartbeats 2000000", "open ServiceCorridor"]
    for variant, verdict in check_world(layout, observed["dressed"]).items():
        prefix = f"corridor_{variant}"
        world = f"{prefix}_world"
        terms = ", ".join(
            world_term(verdict["journeys"][badge]) for badge in ("yellow", "blue")
        )
        result.append(f"def {world} : World := ⟨{terms}⟩")
        claims = []
        for letter in OPTION_PAIRS:
            proposition = f"option{letter} {world}"
            claim = proposition if letter in answers[variant] else f"¬ ({proposition})"
            result.append(theorem(f"{prefix}_world_option_{letter.lower()}", claim))
            claims.append(claim)
        result.append(theorem(f"{prefix}_gt", " ∧ ".join(f"({c})" for c in claims)))
        if variant in observed["gate_bands"]:
            result.extend(local_gate_proofs(prefix, observed["gate_bands"][variant]))
    return (
        result
        + local_turn_proofs(observed)
        + full_source_proofs(answers, observed)
        + omission_proofs(observed, answers)
    )


def omission_proofs(observed: Record, answers: dict[str, str]) -> list[str]:
    ids = observed["view_ids"]
    rgb = observed["view_rgb_signatures"]
    if (
        ids["base"] != ids["twin"]
        or rgb["base"] != rgb["twin"]
        or "A" not in answers["base"]
        or "A" in answers["twin"]
    ):
        return []

    signatures = ", ".join(json.dumps(value) for value in rgb["base"])
    result = [
        f"def observedRGB (_ : Bool) : List String := [{signatures}]",
        "def variantWorld (twin : Bool) := if twin then corridor_twin_world else corridor_base_world",
        "def controlOptionA (twin : Bool) : Prop := optionA (variantWorld twin)",
    ]
    for variant, boolean in (("base", "false"), ("twin", "true")):
        result.append(
            theorem(
                f"corridor_{variant}_source_ambiguous",
                f"OptionsUnderdetermined (fun v => observedRGB v = observedRGB {boolean}) [controlOptionA]",
                "ambiguityFromPair false true _ controlOptionA _ (by simp) (by decide) (by decide) "
                "corridor_base_world_option_a corridor_twin_world_option_a",
            )
        )
    return result


def option_contract(
    options: dict[str, str], answers: dict[str, str], observed: Record
) -> list[str]:
    if options != CASE.options:
        raise ValueError(
            "The four options differ from the certified route comparisons."
        )
    return []
