"""Freeze measured tide trails, support heights, and exact plumb drop bounds."""

from json import dumps, loads
from math import hypot, isclose
from pathlib import Path

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_047_tide_mark_trough.geometry import (
    OPTIONS,
    Record,
    audit_world,
    equal_height_band,
    tide_line,
)
from spatial_benchmark.dataset.cases.case_047_tide_mark_trough.layout import (
    BORED_RING_RADIUS,
    CORE,
    QUERY,
    RING_RADIUS,
    RING_THICKNESS,
    TWIN,
    WORLD_NAMES,
    layout,
    role_state,
)
from .rgb import read_packet

PREFIX = "tide_mark_trough"
STATES = {"base": "base", "twin": TWIN}


def validate_scene(authored: Record, render: Record) -> list[str]:
    if (
        authored != layout()
        or authored != render["authored_layout"]
        or render["stage"] != "dressed"
    ):
        raise ValueError(
            "The evaluated court geometry no longer matches the staged vat."
        )
    for node in authored["worlds"].values():
        audit_world(node)

    for capture in render["captures"]:
        role, state = role_state(capture["variant"], capture["view"])
        observed = capture["findings"]
        node = authored["worlds"][state]
        if (
            (role, state) != (observed["role"], observed["world"])
            or observed["device"] != "CPU"
            or observed["engine"] != "CYCLES"
            or not observed["camera_ortho"]
        ):
            raise ValueError(
                "The frozen RGB capture lost its CPU orthographic geometry."
            )
        if role in (1, 2):
            face = "front" if role == 1 else "side"
            c, s = tide_line(node, face)
            if observed["plane_sections"] != [c, s] or observed["stage_face"] != face:
                raise ValueError(
                    "The photographs differ from the shared still-water plane."
                )
            for u, z in observed["mesh_surface_breaks"]:
                if abs(z - (c + s * u)) > 0.00111:
                    raise ValueError(
                        "The visible lime boundary has drifted outside its mineral edge roughness."
                    )
        if role in (3, 5):
            for letter, tool in observed["hangers"].items():
                source = node["hanger_eye_centers"][letter]
                actual = tool["eye_xyz"]
                if role == 3 and actual != source:
                    raise ValueError(
                        "A measured eye is displaced from its operative case position."
                    )
                if (
                    actual[2] != source[2]
                    or tool["bore_radius"] != BORED_RING_RADIUS
                    or tool["bore_thickness"] != RING_THICKNESS
                    or len(tool["object_names"]) != 4
                ):
                    raise ValueError(
                        "The same magnetic-base hanger and bore must be photographed in both roles."
                    )
                if not isclose(actual[0] - tool["stem_xyz"][0], 0.16, abs_tol=1e-9):
                    raise ValueError(
                        "The plumb passage needs a true lateral offset from its supporting post."
                    )
            if role == 5 and any(abs(p[2]) > 1e-9 for p in observed["stand_zero_xyz"]):
                raise ValueError(
                    "The removable hanger zero datum must coincide with the stand's supporting face."
                )
        if role == 4:
            for letter, (p, q) in observed["patch_xyz"].items():
                if [p[0], p[1], q[0], q[1]] != node["floor_patches"][letter]:
                    raise ValueError(
                        "A photographed patch changes shape outside the authored state."
                    )
    return [
        "A single historical water plane fits the steel cavity, meets both liner traces, and lies between the floor and rim throughout the vat by affine corner extrema.",
        "Each pale material transition is a part of a finite opaque galvanized liner. Its upper contour departs from its shared plane section by at most 1.1 mm.",
        "The perforated brass loops sit on actual supported, side-offset metal arms and magnetic bases. The side ruler has the same zero elevation as the bases' supporting face.",
        "The plan projection is a true axial camera, with task-relevant depth suppressed by physically axial light. Orthographic plate keys and both meter rules remain photographed.",
    ]


def integer(items: list[float]) -> list[int]:
    return [round(item * 1000) for item in items]


def world_metric(authored: Record, name: str) -> Record:
    node = authored["worlds"][name]
    result = audit_world(node)
    return result | {
        "plane": integer(node["historical_water_plane"]),
        "eyes": {
            key: integer(value) for key, value in node["hanger_eye_centers"].items()
        },
        "patches": {
            key: integer(value) for key, value in node["floor_patches"].items()
        },
    }


def labels(render: Record) -> dict[str, str]:
    return {
        name: world_metric(render["authored_layout"], world)["answer"]
        for name, world in STATES.items()
    }


def reach(pos: list[int], slope: list[int], z: list[int]) -> list[int]:
    extent = [u * v for u in slope for v in z]
    return [1000 * pos[0] + min(extent), 1000 * pos[1] + max(extent)]


def clear_certificate(
    sample: Record, projections: dict[str, list[list[int]]]
) -> Record:
    slope_x = sample["front"]["slope_thousandths"]
    slope_y = sample["side"]["slope_thousandths"]
    max_slope = hypot(max(map(abs, slope_x)), max(map(abs, slope_y))) / 1000
    rim_guard = BORED_RING_RADIUS - max_slope * RING_THICKNESS / 2
    if slope_x[0] <= 0 or rim_guard < 0.015:
        raise ValueError(
            "The old plumb direction must clear its own open eye and point away from the arm."
        )
    min_between = 1.0
    for label, eye in sample["eye_bands"].items():
        coords = [
            (min(pair[0], measured[0] / 1000), max(pair[1], measured[1] / 1000))
            for pair, measured in zip(eye[:2], projections[label], strict=True)
        ]
        if min(800 - abs(end) for pair in coords for end in pair) <= 30:
            raise ValueError("An allowed ray may hit a wall before the floor.")
        for other, bands in sample["eye_bands"].items():
            if other == label:
                continue
            sx, sy = bands[:2]
            # The widest magnetic foot and the full cantilever form a
            # conservative footprint, valid at every possible ray height.
            outer = [
                (sx[0] - 210, sx[1] + 1000 * RING_RADIUS),
                (sy[0] - 50, sy[1] + 50),
            ]
            distance = max(
                max(a - d, c - b) for (a, b), (c, d) in zip(coords, outer, strict=True)
            )
            if distance <= 30:
                raise ValueError(
                    "A competing post cannot be excluded from the whole bounded plumb ray."
                )
            min_between = min(min_between, distance / 1000)
    return {
        "bore_to_ray_margin_m": round(rim_guard, 6),
        "other_hardware_separation_m": round(min_between, 6),
        "own_post_horizontal_clearance_m": 0.11,
    }


def metrology_verdicts(sample: Record) -> Record:
    a = sample["front"]["slope_thousandths"]
    b = sample["side"]["slope_thousandths"]
    projections = {}
    checks = {}
    for letter in OPTIONS:
        x, y, z = sample["eye_bands"][letter]
        x0, y0, x1, y1 = sample["patch_bands"][letter]
        r, s = reach(x, a, z), reach(y, b, z)
        projections[letter] = [r, s]
        lower = min(
            r[0] - 1000 * x0[1],
            s[0] - 1000 * y0[1],
            1000 * x1[0] - r[1],
            1000 * y1[0] - s[1],
        )
        upper = min(
            r[1] - 1000 * x0[0],
            s[1] - 1000 * y0[0],
            1000 * x1[1] - r[0],
            1000 * y1[1] - s[0],
        )
        if lower <= 0 <= upper:
            raise ValueError(
                f"Native uncertainty straddles the {letter} boundary: {lower}, {upper}."
            )
        checks[letter] = {
            "inside": lower > 0,
            "signed_margin_mm": [lower / 1000, upper / 1000],
        }
    return sample | {
        "floor_reach_um": projections,
        "clear_drop_guard": clear_certificate(sample, projections),
        "option_verdicts": checks,
        "answer": "".join(
            letter for letter, result in checks.items() if result["inside"]
        ),
    }


def source(root: Path, authored: Record, render: Record) -> Record:
    by_capture = {(row["variant"], row["view"]): row for row in render["captures"]}
    readings = {}
    records = {}
    for name, inputs in original_images(root).items():
        if [row["view"] for row in inputs] != list(CORE):
            raise ValueError("The five original planes must stay in reviewed order.")
        records[name] = {}
        for row in inputs:
            captured = by_capture[name, row["view"]]
            if captured["sha256"] != row["sha256"]:
                raise ValueError("An original is missing its matching CPU receipt.")
            records[name][row["view"]] = (image_path(root, row["path"]), captured)
    extras = root / "private/control-originals"
    if extras.is_dir():
        for row in render["captures"]:
            if row["view"] <= 5:
                continue
            state = row["findings"]["world"]
            role = row["findings"]["role"]
            path = extras / state / f"{role:02d}.png"
            if sha(path.read_bytes()) != row["sha256"]:
                raise ValueError(
                    "One archived omitted-role world has a changed original."
                )
            records.setdefault(state, {})[role] = (path, row)
    for name, shots in records.items():
        paths = {i: path for i, (path, row) in shots.items()}
        provenance = {i: row["findings"] for i, (path, row) in shots.items()}
        world = world_metric(authored, STATES.get(name, name))
        reads = {
            f"within_{px}px": metrology_verdicts(read_packet(paths, provenance, px))
            for px in (2, 3)
        }
        if any(data["answer"] != world["answer"] for data in reads.values()):
            raise ValueError("Source and world answers disagree.")
        readings[name] = reads
    bounds = {
        label: equal_height_band(authored["worlds"]["base"], label) for label in "ACD"
    }
    if bounds["C"][1] >= bounds["D"][0]:
        raise ValueError("The world admits a spurious common drop height.")
    # Preserve the exact JSON representation across freeze and reproving.
    return loads(
        dumps(
            {
                "readings": readings,
                "a_single_height_cannot_pass_all_m": bounds,
                "assumptions": [
                    "One old still-water plane formed both pale bands while both panels were installed.",
                    "Asymmetric physical fasteners, plus four survey caps, bind the two signed liner charts and the matching tray charts. The two visible scales check length units.",
                    "All rectangle intervals are enclosures of the photographed colored edges. No fixed hidden eye height is used in the source guards.",
                    "The stem axes and floor plane are fixed in the vat frame. The side survey line is the removable unit's zero datum. Bands include independent source pixel allowances.",
                ],
            }
        )
    )


def pair(values: list[str]) -> str:
    return "⟨" + ", ".join(values) + "⟩"


def point(values: list[int]) -> str:
    return pair(list(map(str, values)))


def boxes(values: list[list[int]]) -> str:
    return pair([point(row) for row in values])


def vec(values: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(values) + "].get i)"


def world_term(info: Record) -> str:
    return pair(
        [
            "1",
            *map(str, info["plane"]),
            vec([point(info["eyes"][option]) for option in OPTIONS]),
            vec([point(info["patches"][option]) for option in OPTIONS]),
        ]
    )


def evidence_term(info: Record) -> str:
    front, side = info["front"], info["side"]
    return pair(
        [
            point(front["slope_thousandths"]),
            point(side["slope_thousandths"]),
            *(point(end) for end in front["depth_endpoints_mm"]),
            *(point(end) for end in side["depth_endpoints_mm"]),
            vec([boxes(info["eye_bands"][option]) for option in OPTIONS]),
            vec([boxes(info["patch_bands"][option]) for option in OPTIONS]),
        ]
    )


def claim(obj: str, index: int, yes: bool) -> str:
    pred = f"answer {obj} {index}"
    return pred if yes else "¬ " + pred


def all_of(goals: list[str]) -> str:
    return " ∧ ".join(f"({goal})" for goal in goals)


def emit_world(
    authored: Record, archived: dict[str, str], _report: Record
) -> list[str]:
    lines = [
        "open TideTrough",
        "set_option maxRecDepth 4096",
        "set_option maxHeartbeats 1000000",
    ]
    states = STATES | {
        name: name for name in WORLD_NAMES if name not in STATES.values()
    }
    for name, state in states.items():
        data = world_metric(authored, state)
        stem = f"{PREFIX}_{name}"
        world = stem + "_world"
        lines.append(f"def {world} : World := {world_term(data)}")
        lines.append(
            theorem(stem + "_stillWaterFits", f"wetCorners {world}", "by decide")
        )
        depth = (
            f"(1000 * {world}.intercept) * d + {world}.slopeX * x + {world}.slopeY * y"
        )
        lines.append(
            theorem(
                stem + "_water_interior",
                f"∀ d x y : Int, 0 < d → -800*d ≤ x → x ≤ 800*d → -800*d ≤ y → y ≤ 800*d → "
                f"0 < {depth} ∧ {depth} < (1080000 * {world}.den) * d",
                f"fun _ _ _ hd xl xh yl yh => wetInterior {stem}_stillWaterFits hd xl xh yl yh",
            )
        )
        goals, certs = [], []
        for i, option in enumerate(OPTIONS):
            g = claim(world, i, option in data["answer"])
            n = f"{stem}_world_{option.lower()}"
            lines.append(theorem(n, g, "by decide"))
            goals.append(g)
            certs.append(n)
        lines.append(theorem(stem + "_gt", all_of(goals), pair(certs)))
        if name in archived and data["answer"] != archived[name]:
            raise ValueError("An archived truth differs from the geometric result.")
    lines.append(
        theorem(
            f"{PREFIX}_noCommonDrop",
            "∀ n d : Int, 0 < d → ¬ (230000 * d < 275 * n ∧ 235 * n < 183000 * d)",
            "by\n  intro n d hd g\n  rcases g with ⟨x, y⟩\n  omega",
        )
    )
    base = f"{PREFIX}_base_world"
    straight = f"{PREFIX}_base_vertical_now"
    lines.append(
        f"def {straight} : World := {{ {base} with slopeX := 0, slopeY := 0 }}"
    )
    lines.append(
        theorem(
            f"{PREFIX}_base_straightDown_B",
            all_of(
                [claim(straight, i, option == "B") for i, option in enumerate(OPTIONS)]
            ),
            "by decide",
        )
    )
    return lines


def emit_source(
    options: dict[str, str], _archive: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The statement of the underlying four containment predicates changed."
        )
    lines = []
    for variant, reads in report["readings"].items():
        real = f"{PREFIX}_{variant}_world"
        for key, data in reads.items():
            stem = f"{PREFIX}_{variant}" + ("_px2" if key == "within_2px" else "")
            evidence = stem + "_rgb"
            lines.append(f"def {evidence} : Evidence := {evidence_term(data)}")
            compatible = stem + "_realizable"
            body = (
                "by\n  refine ⟨by decide, by decide, by decide, by decide, by decide, ?_⟩"
                "\n  intro i\n  have indices : i = 0 ∨ i = 1 ∨ i = 2 ∨ i = 3 := by omega"
                "\n  rcases indices with rfl | rfl | rfl | rfl <;> decide"
            )
            lines.extend(
                [
                    theorem(compatible, f"Admits {evidence} {real}", body),
                    theorem(
                        stem + "_exists",
                        f"∃ w, Admits {evidence} w",
                        pair([real, compatible]),
                    ),
                ]
            )
            goals, names = [], []
            for i, option in enumerate(OPTIONS):
                yes = data["option_verdicts"][option]["inside"]
                margin = stem + "_" + option.lower() + "_guard"
                qualifier = "guardedIn" if yes else "guardedOut"
                cert = "certifyIn" if yes else "certifyOut"
                g = claim("w", i, yes)
                name = option_name(stem, option)
                lines.append(
                    theorem(margin, f"{qualifier} {evidence} {i}", "by decide")
                )
                lines.append(
                    theorem(
                        name,
                        f"∀ w, Admits {evidence} w → {g}",
                        f"fun _world observed => {cert} observed {margin}",
                    )
                )
                goals.append(g)
                names.append(f"{name} w h")
            lines.append(
                theorem(
                    stem + "_source",
                    f"∀ w, Admits {evidence} w → " + all_of(goals),
                    "fun w h => " + pair(names),
                )
            )
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    validate_scene,
    labels,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
