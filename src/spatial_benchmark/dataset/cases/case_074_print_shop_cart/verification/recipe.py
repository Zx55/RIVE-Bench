"""Bind the two color overlaps and the measured cart run to the kernel proof."""

from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    LABELS,
    OPTIONS,
    QUERY,
    RAISED_PANELS_Z,
    SHORT_HANDLE_TIP,
    STATES,
)


PREFIX = "print_cart"
COLORS = ("Orange", "Teal", "Cream")
POSITIONS = ("near", "middle", "far")
METHODS = dict(zip(POSITIONS, ("sourceNear", "sourceMiddle", "sourceFar"), strict=True))
PLAN_POINT_RADIUS_PX = 8
NADIR_CAMERA_BASIS = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]


def labels(world: Record) -> dict[str, str]:
    return {variant: LABELS[world["capture_states"][variant]] for variant in VARIANTS}


def intersect(a: list[int], b: list[int]) -> bool:
    return a[0] < b[1] and b[0] < a[1]


def scene_bounds(geometry: Record, stage: str) -> Record:
    handle_x = geometry["handle_x"]
    if stage == "without_layout":
        handle_x = [round(1000 * SHORT_HANDLE_TIP), handle_x[1]]
    panel_x, panel_z = geometry["panel_x"], geometry["panel_z"]
    if stage == "without_height":
        panel_z = [value + round(1000 * RAISED_PANELS_Z) for value in panel_z]
    return {
        "panels": [[panel_x, ending, panel_z] for ending in geometry["panel_bands"]],
        "body": [geometry["body_x"], geometry["body_y"], [30, 710]],
        "handle": [handle_x, geometry["handle_y_outer"], [699, 741]],
    }


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if geometry != world["authored_layout"] or world["capture_states"] != STATES:
        raise ValueError("The evaluated world and staged rack geometry disagree.")

    for variant in VARIANTS:
        evaluated = world["evaluated_geometry"][variant]
        stage = world["capture_states"][variant]
        model = scene_bounds(geometry, stage)
        duration = geometry["rail_end_y"] - geometry["body_y"][0]
        body, arm = model["body"], model["handle"]
        if (
            evaluated["Trolley deck"][:2] != body[:2]
            or evaluated["White stopping crossbar"][1][0] != geometry["stop_y"]
        ):
            raise ValueError(
                "The evaluated cart or physical stop differs from the sighted geometry."
            )
        if evaluated["Exposed side handle bar"][0] != arm[0]:
            raise ValueError("The exposed handle no longer has the reviewed reach.")

        frames = [
            value
            for name, value in evaluated.items()
            if name.startswith("Anodized vertical panel frame")
            and value[0][1] == geometry["panel_x"][1]
        ]
        if [frame[1] for frame in frames] != geometry["panel_bands"]:
            raise ValueError(
                "A right panel edge differs from the reviewed rail occupancy."
            )
        caps = [
            value
            for name, value in evaluated.items()
            if name.startswith("Neutral opaque panel cap")
            and value[2][1] == model["panels"][0][2][1]
        ]
        tracks = [
            value
            for name, value in evaluated.items()
            if name.startswith("Wall-mounted hoist track")
        ]
        if (
            [cap[:2] for cap in caps] != [panel[:2] for panel in model["panels"]]
            or len(tracks) != len(caps)
            or any(
                cap[0][1] - track[0][1] < 100
                for cap, track in zip(caps, tracks, strict=True)
            )
        ):
            raise ValueError("The right panel caps must project past the hoist tracks.")

        rails = [
            box for name, box in evaluated.items() if name.startswith("Cart guide rail")
        ]
        if (
            len(rails) != 2
            or any(rail[1][0] != geometry["rail_end_y"] for rail in rails)
            or duration >= 0
        ):
            raise ValueError(
                "The reverse travel must end at the common back ends of the rails."
            )
        nose_stop = evaluated["White stopping crossbar"]
        if not intersect(nose_stop[0], body[0]) or not intersect(
            nose_stop[2], evaluated["Trolley deck"][2]
        ):
            raise ValueError(
                "The stopping crossbar must meet the cart nose at the endpoint."
            )

        bar = evaluated["Exposed side handle bar.001"]
        near = frames[0]
        if not intersect(bar[0], near[0]) or not intersect(bar[2], near[2]):
            raise ValueError("The solid handle bar has no front-frame witness.")
        if not bar[1][0] <= geometry["handle_y_center"] <= bar[1][1]:
            raise ValueError(
                "The checked trajectory does not start within the solid bar."
            )

        for occupied in (body, arm):
            swept = [
                occupied[0],
                [occupied[1][0] + duration, occupied[1][1]],
                occupied[2],
            ]
            for name, fixed in evaluated.items():
                if not name.startswith(
                    (
                        "Rack support post",
                        "Rack floor plate",
                        "Hanging clip",
                        "Wall-mounted hoist track",
                        "Clutter",
                        "Aisle workroom wall",
                        "White stopping crossbar",
                    )
                ):
                    continue
                if all(
                    intersect(moving, obstacle)
                    for moving, obstacle in zip(swept, fixed, strict=True)
                ):
                    raise ValueError(
                        f"The attempted cart roll reaches fixed object {name}."
                    )

    return [
        "The evaluated cart decks, projecting handle bars, three panel edges, and visible rear rail ends match the typed collision world.",
        "The right-edge contact witness lies inside the solid forward handle bar, outside the grip openings.",
        "Rack posts, floor plates, upper rails, wall, white stop, and unrelated props are clear of the full reverse body and handle sweep.",
    ]


def print_color(rgb: tuple[int, int, int]) -> str:
    red, green, blue = rgb
    if green > red + 12 and abs(green - blue) < 18:
        return "Teal"
    if red > 1.26 * green and red > 1.65 * blue:
        return "Orange"
    if red >= green - 5 and green > blue + 8:
        return "Cream"
    raise ValueError(f"The grip mark cannot support a panel color: {rgb}.")


def check_height(image: Image.Image, marks: Record) -> None:
    """Bracket the purple handle with two visible points on the near neutral edge."""
    near, middle, far = marks["panel_columns"]
    handle_x, handle_y = marks["handle"]
    high, low = marks["near_edge_rows"]
    tolerance = 8
    if not (
        near + tolerance < handle_x < middle - tolerance < far - 2 * tolerance
        and high + tolerance < handle_y < low - tolerance
    ):
        raise ValueError("The side view does not separate the handle and panel marks.")

    red, green, blue = image.getpixel((handle_x, handle_y))
    if red - green < 24 or blue - green < 12:
        raise ValueError("The side-view mark does not sample the purple handle.")
    for row in (high, low):
        pixel = image.getpixel((near, row))
        surrounding = [image.getpixel((near + dx, row)) for dx in (-16, 16)]
        if max(pixel) - min(pixel) > 12 or any(
            sum(neighbour) - sum(pixel) < 30 for neighbour in surrounding
        ):
            raise ValueError(
                "A height mark does not sample the continuous neutral edge."
            )


def check_plan(image: Image.Image, marks: Record) -> dict[str, int]:
    """Check a single image column shared by the exposed cap and the solid bar."""
    near, middle, far = marks["panel_depth_rows"]
    cap_right_edges = marks["panel_cap_right_edges"]
    cap_columns = marks["near_cap_columns"]
    bar_x, bar_y = marks["solid_bar"]
    handle_front, handle_rear = marks["handle_rows"]
    stop, nose, rear = marks["stop_y"], marks["cart_nose_y"], marks["cart_rear_y"]
    rail_ends = marks["rail_ends"]
    travel = min(y for _, y in rail_ends) - rear
    radius = PLAN_POINT_RADIUS_PX

    # The test column is fixed in this image. Each observed endpoint receives
    # its own radius, including all four terms in the swept depth comparison.
    margins = {
        "fixed_column_within_cap_strip": min(
            bar_x - cap_columns[0], cap_columns[1] - bar_x
        )
        - radius,
        "body_clear_of_all_panel_caps": marks["body_left_x"]
        - max(cap_right_edges)
        - 2 * radius,
        "near_cap_initially_behind_handle": near[0] - handle_rear - 2 * radius,
        "solid_bar_finishes_behind_near_cap": bar_y + travel - near[1] - 4 * radius,
        "middle_cap_ahead_of_handle": handle_front - middle[1] - 2 * radius,
        "far_cap_ahead_of_handle": handle_front - far[1] - 2 * radius,
        "positive_reverse_travel": travel - 2 * radius,
        "stop_ahead_of_cart": nose - stop - 2 * radius,
    }
    if (
        min(margins.values()) <= 0
        or not handle_front <= bar_y <= handle_rear
        or not all(lo < hi for lo, hi in (near, middle, far))
    ):
        raise ValueError("The nadir marks do not support the complete reverse sweep.")

    def neutral(x: int, y: int) -> bool:
        red, green, blue = image.getpixel((x, y))
        contrast = max(red, green, blue) - min(red, green, blue)
        return contrast <= 13 and red - min(green, blue) <= 3

    def deck(x: int, y: int) -> bool:
        red, _, blue = image.getpixel((x, y))
        return blue - red >= 20

    for x, depth in zip(cap_right_edges, (near, middle, far), strict=True):
        row = sum(depth) // 2
        if (
            not neutral(x - radius, row)
            or neutral(x + radius, row)
            or neutral(x - radius, depth[0] - radius)
            or neutral(x - radius, depth[1] + radius)
        ):
            raise ValueError("The cap marks must bracket the visible right tip.")

    cap_row = sum(near) // 2
    columns = range(cap_columns[0], cap_columns[1] + 1)
    if not all(neutral(x, cap_row) and neutral(x, bar_y) for x in columns):
        raise ValueError("The exposed cap and solid aluminum bar lack a shared strip.")
    if neutral(bar_x, bar_y - radius) or neutral(bar_x, bar_y + radius):
        raise ValueError("The bar mark does not identify a distinct aluminum bar.")

    def plum(x: int, y: int) -> bool:
        red, green, blue = image.getpixel((x, y))
        return red - green >= 24 and blue - green >= 12

    grip_x = marks["grip_x"]
    if (
        not plum(grip_x, bar_y)
        or plum(grip_x, handle_front - radius)
        or plum(grip_x, handle_rear + radius)
    ):
        raise ValueError("The handle marks do not bracket the connected purple grip.")

    body_left = marks["body_left_x"]
    cart_center_x = (rail_ends[0][0] + rail_ends[1][0]) // 2
    cart_center_y = (nose + rear) // 2
    if (
        deck(body_left - radius, cart_center_y)
        or not deck(body_left + radius, cart_center_y)
        or deck(cart_center_x, nose - radius)
        or not deck(cart_center_x, nose + radius)
        or not deck(cart_center_x, rear - radius)
        or deck(cart_center_x, rear + radius)
    ):
        raise ValueError("The plan marks do not bracket the visible blue deck edges.")
    stop_white = sum(image.getpixel((cart_center_x, stop - radius // 2)))
    past_stop = sum(image.getpixel((cart_center_x, stop + radius)))
    if stop_white - past_stop <= 45:
        raise ValueError("The white stop must sit ahead of the blue cart.")
    for x, end in rail_ends:
        before = sum(image.getpixel((x, end - radius)))
        after = sum(image.getpixel((x, end + radius)))
        if after - before <= 75:
            raise ValueError("A marked travel endpoint does not bracket a rail end.")

    return margins


def source(root: Path, geometry: Record, world: Record) -> Record:
    evidence = read_json(root / "private/observations.json")
    selected = original_images(root)
    captures = {(row["variant"], row["view"]): row for row in world["captures"]}
    margins_by_variant = {}
    for variant in VARIANTS:
        observations = evidence[variant]
        if [row["view"] for row in selected[variant]] != [1, 2, 3, 4]:
            raise ValueError(
                "The sufficient photos are the two grip crops, side view and layout view."
            )
        for record in selected[variant]:
            view = record["view"]
            if (
                record["sha256"] != observations["view_hashes"][str(view)]
                or record["sha256"] != captures[variant, view]["sha256"]
            ):
                raise ValueError(
                    f"The manually marked observations do not bind view {view} of {variant}."
                )

        order = geometry["orders"][STATES[variant]]
        if observations["overlap_pairs"] != [order[:2], order[1:]]:
            raise ValueError(
                "The two recorded grip witnesses must establish the declared ordered pair relations."
            )
        for record, (front, rear) in zip(
            selected[variant][::2], observations["overlap_pairs"], strict=True
        ):
            mark = observations["grip_marks"][str(record["view"])]
            with Image.open(root / record["path"]) as loaded:
                rgb = loaded.convert("RGB")
                colors = [
                    print_color(rgb.getpixel(tuple(mark[key])))
                    for key in ("outer_face", "opening", "visible_behind")
                ]
            if colors != [front, rear, rear]:
                raise ValueError(
                    f"The sampled foreground and the two views of the rear face disagree: {colors}."
                )
        side_view = selected[variant][1]
        with Image.open(root / side_view["path"]) as image:
            check_height(image.convert("RGB"), observations["height_pixels"])
        plan_view = selected[variant][3]
        camera = captures[variant, plan_view["view"]]["findings"]
        if (
            camera.get("projection") != "ORTHO"
            or camera.get("camera_basis") != NADIR_CAMERA_BASIS
        ):
            raise ValueError(
                "The plan must be an axis-aligned orthographic nadir view."
            )
        with Image.open(root / plan_view["path"]) as image:
            margins_by_variant[variant] = check_plan(
                image.convert("RGB"), observations["layout_pixels"]
            )

    return evidence | {
        "source_model": (
            "Both close-ups face inward from the same open end. Their grips establish "
            "the panel order. The orthographic nadir view reduces SeenPlan to floor-plane "
            "comparisons without mixing height into lateral reach. The same image column "
            "passes through the exposed near panel cap and the continuous upper handle bar. "
            "The level side view places the handle between two points of the near panel "
            "edge with an eight-pixel comparison allowance in SeenHeight."
        ),
        "plan_point_radius_px": PLAN_POINT_RADIUS_PX,
        "plan_margins_px": margins_by_variant,
    }


def row(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def arr(values: list[str]) -> str:
    return (
        "fun k => "
        + " ".join(
            f"if k = {idx} then {value} else" for idx, value in enumerate(values[:-1])
        )
        + " "
        + values[-1]
    )


def world_term(geometry: Record, stage: str) -> str:
    shapes = scene_bounds(geometry, stage)

    def box(coordinates: list[list[int]]) -> str:
        return row([row([str(endpoint) for endpoint in span]) for span in coordinates])

    order = geometry["orders"][stage]
    return row(
        [
            arr([str(order.index(color)) for color in COLORS]),
            arr([box(panel) for panel in shapes["panels"]]),
            box(shapes["body"]),
            box(shapes["handle"]),
            str(geometry["handle_y_center"]),
            str(geometry["rail_end_y"]),
        ]
    )


def predicate(world: str, letter: str) -> str:
    return (
        f"NoHit {world}"
        if letter == "D"
        else f"Hits {world} {OPTIONS_ORDER.index(letter)}"
    )


OPTIONS_ORDER = tuple(OPTIONS)


def verdict(world: str, letter: str, answer: str) -> str:
    return ("" if letter == answer else "¬ ") + predicate(world, letter)


def all_verdicts(world: str, answer: str) -> str:
    return " ∧ ".join(verdict(world, letter, answer) for letter in OPTIONS)


def proof_text(
    geometry: Record, answers: dict[str, str], evidence: Record
) -> list[str]:
    output = ["open PrintCart"]
    for variant in VARIANTS:
        stage = STATES[variant]
        name = f"{PREFIX}_{variant}"
        order = geometry["orders"][stage]
        world, observed = f"{name}_world", f"{name}_order"
        output.append(f"def {world} : World := {world_term(geometry, stage)}")
        output.append(
            f"def {observed} : OrderWitness := {row([str(COLORS.index(color)) for color in order])}"
        )
        output.append(
            f"theorem {name}_gt : {all_verdicts(world, answers[variant])} := by decide\n#print axioms {name}_gt"
        )
        output.append(
            f"theorem {name}_observes : Admits {observed} {world} := by\n"
            f"  unfold Admits FirstPair SecondPair SeenRun SeenPlan SeenHeight Meet Interval.Contains\n  decide\n#print axioms {name}_observes"
        )

        for letter in OPTIONS:
            theorem = option_name(name, letter)
            statement = verdict("w", letter, answers[variant])
            if letter == "D":
                index = OPTIONS_ORDER.index(answers[variant])
                accessor = ("1", "2.1", "2.2")[index]
                proof = f"  intro none\n  exact none.{accessor} ({option_name(name, answers[variant])} w seen)"
            else:
                position = POSITIONS[order.index(OPTIONS[letter].split()[0])]
                proof = f"  exact {METHODS[position]} seen"
            output.append(
                f"theorem {theorem} (w : World) (seen : Admits {observed} w) : {statement} := by\n{proof}\n#print axioms {theorem}"
            )

        conclusions = row([f"{option_name(name, letter)} w seen" for letter in OPTIONS])
        output.append(
            f"theorem {name}_source (w : World) (seen : Admits {observed} w) : {all_verdicts('w', answers[variant])} := {conclusions}\n#print axioms {name}_source"
        )

    for omitted, stage in (
        ("first", "without_first"),
        ("second", "without_second"),
        ("layout", "without_layout"),
        ("height", "without_height"),
    ):
        world = f"{PREFIX}_{stage}_world"
        output.append(f"def {world} : World := {world_term(geometry, stage)}")
        first = f"FirstPair {world} {PREFIX}_base_order"
        second = f"SecondPair {world} {PREFIX}_base_order"
        known = {
            "first": f"{second} ∧ SeenRun {world}",
            "second": f"{first} ∧ SeenRun {world}",
            "layout": f"{first} ∧ {second} ∧ SeenHeight {world}",
            "height": f"{first} ∧ {second} ∧ SeenPlan {world}",
        }[omitted]
        name = f"{PREFIX}_omission_{omitted}"
        output.append(
            f"theorem {name} : {known} ∧ {all_verdicts(world, LABELS[stage])} := by\n"
            f"  simp only [FirstPair, SecondPair, SeenRun, SeenPlan, SeenHeight, Meet, Interval.Contains]\n  decide\n#print axioms {name}"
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
