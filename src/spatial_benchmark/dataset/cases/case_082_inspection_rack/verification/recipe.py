"""Verify paired occlusions, physical sight paths and source-ranged apertures."""

from fractions import Fraction
from itertools import product
from math import ceil, floor
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    OPTIONS,
    PRIVATE,
    PUBLIC,
    QUERY,
    SOURCE,
    eye,
    geometry,
    population,
    pose,
    slots,
)

ANSWERS = {
    "base": "B",
    "twin": "C",
    "swap_far": "C",
    "altered_slot": "C",
    "moved_eye": "A",
}
MARGIN = {"eye_mm": 6, "mark_mm": 5, "rail_mm": 5, "slot_mm": 6}
PANEL = " installed screen"


def labels(_world: Record) -> dict[str, str]:
    return {name: ANSWERS[name] for name in ("base", "twin")}


def order_key(state: Record) -> str:
    return "".join(s[0] for s in state["order"])


def mark_mm(layout: Record) -> Record:
    return {
        "eye": [round(v * 1000) for v in layout["eye"]],
        "rail": [round(v * 1000) for v in layout["rail_y"]],
        "back_y": round(layout["back_y"] * 1000),
        "dots": {
            letter: round(1000 * row["x"]) for letter, row in layout["dots"].items()
        },
    }


def literal_windows(state: Record) -> Record:
    return {
        name: [[round(1000 * a), round(1000 * b)] for a, b in slots(name, state)]
        for name in ("red", "blue", "green")
    }


def bundle(counts: Record, layout: Record, source: bool) -> Record:
    """All endpoint combinations bound a linear-fractional ray on an ordered slab."""
    err_eye = MARGIN["eye_mm"] if source else 0
    err_marker = MARGIN["mark_mm"] if source else 0
    half = round(500 * layout["thickness"])
    face_error = MARGIN["rail_mm"] if source else 0
    slab = half + face_error
    target_radius = round(1000 * layout["dot_radius"]) + err_marker
    e_x, e_y = counts["eye"]
    target_y = counts["back_y"]
    outer = {}
    for option, center in counts["dots"].items():
        outer[option] = []
        depths = counts["rail"][1:]
        faces = [(y - slab, y + slab) for y in depths]
        faces.extend((y - half - face_error, y - half + face_error) for y in depths)
        for plane in faces:
            points = []
            for ex, ey, tx, ty, at in product(
                (e_x - err_eye, e_x + err_eye),
                (e_y - err_eye, e_y + err_eye),
                (center - target_radius, center + target_radius),
                (target_y - target_radius, target_y + target_radius),
                plane,
            ):
                if not ey < at < ty:
                    raise ValueError(
                        "The optical slab must lie between the eye and the marker."
                    )
                points.append(Fraction(ex) + Fraction((tx - ex) * (at - ey), ty - ey))
            outer[option].append([floor(min(points)), ceil(max(points))])
    return outer


def geometry_checks(layout: Record, world: Record) -> list[str]:
    if (
        layout != geometry()
        or world["authored_layout"] != layout
        or world["stage"] != "dressed"
    ):
        raise ValueError("The same prepared and installed rack must be rendered.")
    entries = {(row["variant"], row["view"]): row for row in world["captures"]}
    expected = {("base", n) for n in (*PUBLIC, *PRIVATE)} | {
        ("twin", n) for n in PUBLIC
    }
    if set(entries) != expected or len(entries) != len(world["captures"]):
        raise ValueError(
            "The four physical omission controls and extra photograph are missing."
        )
    for (variant, n), row in entries.items():
        role = n % 10
        kind = population(variant, n)
        state = layout["worlds"][kind]
        f = row["findings"]
        if (
            f["device"] != "CPU"
            or f["world"] != kind
            or f["role"] != role
            or f["pose"] != pose(role)
            or f["order"] != state["order"]
        ):
            raise ValueError(f"Native stage provenance mismatch at {variant}/{n}.")
        m = f["visible_mesh"]
        actual = state["order"]
        if role in (1, 2, 5):
            pair = {1: ("red", "blue"), 2: ("blue", "green"), 5: ("blue", "red")}[role]
            leading = pair[0] if role == 5 else min(pair, key=actual.index)
            mesh = leading + (" spare screen" if role == 5 else PANEL)
            stop = (
                "Dark neighboring rack front stop"
                if role == 5
                else "Pale queried rack front stop"
            )
            if m["overlap"] != mesh or m["stop"] != stop:
                raise ValueError(
                    f"The expected edge or rack stop is not visible at {variant}/{n}: {m}."
                )
        if role == 1:
            removed = actual[0] + PANEL
            answer = ANSWERS["twin" if kind == "swap_near" else kind]
            for key, hits in f["proxy_bundle"].items():
                clear = {None, f"Back-board dot {key}"}
                allowed = {name + PANEL for name in actual[1:]}
                if removed in hits or any(hit not in allowed | clear for hit in hits):
                    raise ValueError(
                        f"Unexpected opaque object in the live sightline: {hits}."
                    )
                if key == answer and any(hit not in clear for hit in hits):
                    raise ValueError(
                        f"The physical winning dot intersects a surviving plate: {hits}."
                    )
                if key != answer and any(hit not in allowed for hit in hits):
                    raise ValueError(
                        f"A rejected dot has a clear evaluated ray: {hits}."
                    )
        if role == 3:
            for name in layout["screens"]:
                for j in range(2):
                    if m[f"{name}_pin_{j}"] != name + " prepared panel":
                        raise ValueError(
                            "An upper registration pin is occluded or out of view."
                        )
                for j, _ in enumerate(slots(name, state)):
                    if m[f"{name}_open_{j}"] != "Craft room and preparation workbench":
                        raise ValueError("A viewed recess is not a true open slot.")
                    for side in ("left", "right"):
                        if m[f"{name}_{side}_{j}"] != name + " prepared panel":
                            raise ValueError("A measured aperture edge is occluded.")
        if role == 4:
            if m["eye_rim"] != "Tilted brass eye guide" or any(
                m[f"dot_{k}"] != f"Back-board dot {k}" for k in OPTIONS
            ):
                raise ValueError(
                    "The brass guide and back-board dots must share the registration."
                )
            if any(
                m[f"rail_{j}_pin_{i}"] != "Pale queried rack"
                for j in range(3)
                for i in range(2)
            ):
                raise ValueError(
                    "The measured rail pins have the wrong rack association."
                )
            if any(
                m[f"{side}_stop"] != "Pale queried rack front stop"
                for side in ("left", "right")
            ):
                raise ValueError(
                    "The pale end stop failed to bind the empty-bed and edge views."
                )
    return [
        "Native front rays witness the two genuine screen occlusions at different exposed edges and the two matching pale rack stops.",
        "The same three physical screens are photographed on the prep bench and in the mounted phase. Fixed pin pairs register x on all panels.",
        "The empty-rack view includes the tilted open brass guide, both rack stops, all three rail positions and the four dots.",
        "The eye and mark centers share the open height band. The full marker bundles fit through the brass guide. The source calculation includes both faces of each eighteen-millimeter slab.",
        "Evaluated rays from the actual guide center to all eight corners of each marker's conservative box confirm a clear winning bundle and an opaque screen on every rejected ray.",
    ]


def to_x(p: Record, key: str, first: str, second: str) -> float:
    scale = 816 / (p[second][0] - p[first][0])
    return -414 + (p[key][0] - p[first][0]) * scale


def read_dimensions(prep: Record, bed: Record, layout: Record) -> tuple[Record, Record]:
    a, b = "rail_0_pin_0", "rail_0_pin_1"
    t = 816 / (bed[b][0] - bed[a][0])
    y0 = bed[a][1]
    dims = {
        "eye": [
            round(to_x(bed, "eye_center", a, b)),
            round(-37 + (y0 - bed["eye_center"][1]) * t),
        ],
        "rail": [round((y0 - bed[f"rail_{j}_pin_0"][1]) * t) for j in range(3)],
        "back_y": round(-37 + (y0 - bed["dot_A"][1]) * t),
        "dots": {k: round(to_x(bed, f"dot_{k}", a, b)) for k in OPTIONS},
    }
    windows = {}
    for name, frame in layout["screens"].items():
        a, b = f"{name}_pin_0", f"{name}_pin_1"
        windows[name] = []
        for j, _ in enumerate(frame["slots"]):
            left = to_x(prep, f"{name}_left_{j}", a, b) + 3
            right = to_x(prep, f"{name}_right_{j}", a, b) - 3
            windows[name].append([round(left), round(right)])
    return dims, windows


def source(root: Path, layout: Record, world: Record) -> Record:
    evidence = read_json(root / "observations.json")
    if (
        evidence["inputs_sha256"] != sha((root / "inputs.json").read_bytes())
        or evidence["uncertainty"] != MARGIN
    ):
        raise ValueError("The physical window bands are bound to another packet.")
    entries = {(row["variant"], row["view"]): row for row in world["captures"]}
    for variant, images in original_images(root).items():
        if tuple(row["view"] for row in images) != SOURCE:
            raise ValueError(
                "Both edge photos, the prepared shapes and empty bed are required."
            )
        annotated = evidence["variants"][variant]
        for row in images:
            role = row["view"]
            panel = annotated["views"][str(role)]
            native = entries[variant, role]
            if panel["sha256"] != row["sha256"] or native["sha256"] != row["sha256"]:
                raise ValueError("A review plate is linked to the wrong original.")
            coords = native["findings"]["edge_marks"]
            if set(panel["pixels"]) != set(coords):
                raise ValueError("A verified optical landmark is missing.")
            for key, p in coords.items():
                if (
                    max(
                        abs(a - b) for a, b in zip(p, panel["pixels"][key], strict=True)
                    )
                    > 2
                ):
                    raise ValueError(
                        "A native endpoint is missing the documented coordinate."
                    )
        dims, windows = read_dimensions(
            annotated["views"]["3"]["pixels"], annotated["views"]["4"]["pixels"], layout
        )
        if dims != annotated["registered_mm"] or windows != annotated["window_mm"]:
            raise ValueError(
                "Reconcile the registered positions with both calibrated images."
            )
        if bundle(dims, layout, True) != annotated["sight_bundle_mm"]:
            raise ValueError("The finite-thickness sight envelope has changed.")
        found = (
            entries[variant, 1]["findings"]["visible_mesh"]["overlap"],
            entries[variant, 2]["findings"]["visible_mesh"]["overlap"],
        )
        if annotated["near_red"] != (found[0] == "red installed screen") or annotated[
            "far_blue"
        ] != (found[1] == "blue installed screen"):
            raise ValueError(
                "The front-versus-back edge reading disagrees with the plate colors."
            )
    if (
        evidence["variants"]["base"]["window_mm"]
        != evidence["variants"]["twin"]["window_mm"]
        or evidence["variants"]["base"]["sight_bundle_mm"]
        != evidence["variants"]["twin"]["sight_bundle_mm"]
    ):
        raise ValueError("The chosen alternate differs by mounting order only.")
    return evidence


def angle_state(layout: Record, state: Record) -> Record:
    dims = mark_mm(layout)
    dims["eye"] = [round(1000 * v) for v in eye(state)]
    return dims


def term(values: list[object]) -> str:
    return "⟨" + ", ".join(map(str, values)) + "⟩"


def span_text(windows: Record) -> str:
    return term(
        [
            "[" + ", ".join(term(p) for p in windows[key]) + "]"
            for key in ("red", "blue", "green")
        ]
    )


def bundle_text(rays: Record) -> str:
    return term([term([term(p) for p in rays[k]]) for k in OPTIONS])


def verdict_lines(
    stem: str, windows: str, rays: str, mode: str, tol: int, answer: str
) -> list[str]:
    result = []
    for i, key in enumerate(OPTIONS):
        test = "pathClear" if key == answer else "wholeBlocked"
        result.append(
            theorem(
                f"{stem}_{key.lower()}",
                f"{test} {windows} {rays} {tol} .{mode} {i} = true",
            )
        )
    return result


def proofs(layout: Record, answers: dict[str, str], _obs: Record) -> list[str]:
    if answers != labels({}):
        raise ValueError("The finite eye answer map changed.")
    out = ["open InspectionRack"]
    for tag, winner in ANSWERS.items():
        kind = population(tag, 1) if tag in ("base", "twin") else tag
        state = layout["worlds"][kind]
        symbol = f"rack_{tag}"
        slits = symbol + "_slots"
        rays = symbol + "_sight"
        o = order_key(state)
        out.extend(
            [
                f"def {slits} : WindowSet := {span_text(literal_windows(state))}",
                f"def {rays} : ViewBundle := {bundle_text(bundle(angle_state(layout, state), layout, False))}",
            ]
        )
        out += verdict_lines(symbol + "_exact", slits, rays, o, 0, winner)
        out.append(
            theorem(
                symbol + "_gt",
                f"pathClear {slits} {rays} 0 .{o} {list(OPTIONS).index(winner)} = true",
                symbol + "_exact_" + winner.lower(),
            )
        )
    dims = mark_mm(layout)
    width = round(1000 * layout["dot_radius"])
    projected = {key: [[x - width, x + width]] * 4 for key, x in dims["dots"].items()}
    out.append(f"def rack_parallel_guess : ViewBundle := {bundle_text(projected)}")
    for i, key in enumerate(OPTIONS):
        wanted = "true" if key in ("A", "B") else "false"
        out.append(
            theorem(
                f"rack_parallel_{key.lower()}",
                f"pathClear rack_base_slots rack_parallel_guess 0 .rbg {i} = {wanted}",
            )
        )
    return out


def option_proofs(options: Record, answers: dict[str, str], obs: Record) -> list[str]:
    if options != OPTIONS:
        raise ValueError("The photographs use the four fixed ordered dot colors.")
    var = obs["variants"]["base"]
    out = [
        f"def rack_read_slots : WindowSet := {span_text(var['window_mm'])}",
        f"def rack_read_rays : ViewBundle := {bundle_text(var['sight_bundle_mm'])}",
    ]
    for o, winner in (
        ("rbg", "B"),
        ("rgb", "C"),
        ("brg", "C"),
        ("bgr", "C"),
        ("grb", "C"),
    ):
        out += verdict_lines(
            f"rack_read_{o}", "rack_read_slots", "rack_read_rays", o, 6, winner
        )
    out.extend(
        [
            theorem(
                "rack_omit_near_all_orders",
                "∀ o : RailOrder, farBlue o = true → (o = .rbg ∨ o = .brg ∨ o = .bgr)",
                "by intro o h; exact onlyFarEdge h",
            ),
            theorem(
                "rack_omit_far_all_orders",
                "∀ o : RailOrder, nearRed o = true → (o = .rbg ∨ o = .rgb ∨ o = .grb)",
                "by intro o h; exact onlyNearEdge h",
            ),
        ]
    )
    for v, winner in answers.items():
        near = "true" if obs["variants"][v]["near_red"] else "false"
        far = "true" if obs["variants"][v]["far_blue"] else "false"
        tag = f"rack_{v}"
        head = f"∀ o : RailOrder, nearRed o = {near} → farBlue o = {far} → "
        for i, key in enumerate(options):
            mode = "pathClear" if key == winner else "wholeBlocked"
            prop = (
                head
                + f"InspectionRack.{mode} rack_read_slots rack_read_rays 6 o {i} = true"
            )
            if v == "base":
                proof = f"by intro o a b; have h := bothOriginalEdges a b; rw [h]; exact rack_read_rbg_{key.lower()}"
            else:
                proof = f"by intro o a b; rcases bothTwinEdges a b with rfl|rfl; exact rack_read_brg_{key.lower()}; exact rack_read_bgr_{key.lower()}"
            out.append(theorem(option_name(tag, key), prop, proof))
            if key == winner:
                out.append(theorem(tag + "_source", prop, option_name(tag, key)))
    return out


RECIPE = Recipe(
    QUERY,
    "rack",
    source,
    proofs,
    geometry_checks,
    labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
