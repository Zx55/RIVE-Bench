"""Bind source-only orientation witnesses and six-distance geometry to Lean."""

from itertools import combinations
from math import hypot
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import image_path, original_images
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_046_pavilion_survey_frames.geometry import (
    DATA,
    UPPER_EDGE,
    frame,
    locating_edge,
    matches,
    reference,
    signed_volume,
    upper_socket,
)
from spatial_benchmark.dataset.cases.case_046_pavilion_survey_frames.layout import (
    CAMERAS,
    CONTROL_STATES,
    CORE,
    OPTIONS,
    QUERY,
    STATE_TWIN,
    geometry,
    state_for,
)
from .rgb import ORDER, inversions, pixels, read_packet

PREFIX = "pavilion_survey"
STATES = {"base": "base", "twin": STATE_TWIN} | {
    state: state for state in CONTROL_STATES[1:]
}
BOX_POS = ((1, -1, -1), (1, 1, 1), (-1, 1, -1), (-1, -1, 1))


def unit_distance_table(points: dict[str, list[float]]) -> None:
    for p, q in combinations(points.values(), 2):
        if abs(sum((b - a) ** 2 for a, b in zip(p, q, strict=True)) - 4) > 0.000015:
            raise ValueError(
                "A visible or covered target departs from the shared six center distances."
            )


def check_geometry(layout: Record, rendered: Record) -> list[str]:
    if (
        rendered["authored_layout"] != layout
        or layout != geometry()
        or rendered["stage"] != "dressed"
    ):
        raise ValueError("The photographed parts belong to a different layout.")
    available = set()
    for capture in rendered["captures"]:
        details = capture["findings"]
        role, state = state_for(capture["variant"], capture["view"])
        available.add((role, state))
        if (
            details["state"] != state
            or details["role"] != role
            or details["device"] != "CPU"
            or details["camera_type"] != "ORTHO"
        ):
            raise ValueError("Unexpected render state, camera type, or device.")
        data = details["parts"]
        if role < 3:
            bar = data["bars"][0]
            part = "upper" if role == 1 else "lower"
            row = layout["reference"][part]
            colors = [row["indexed_color"], row["free_color"]]
            if state == f"exchange_{part}_balls":
                colors.reverse()
            if bar["covered"] or bar["part"] != part or bar["colors"] != colors:
                raise ValueError(
                    "The open bar's index colors do not agree with the fixed carriers."
                )
            for color, rays in zip(
                bar["colors"], details["pixels"][part]["target_rays"], strict=True
            ):
                if len(rays) != 9 or any(
                    not hit.startswith(f"Fixed {color} target") for hit in rays
                ):
                    raise ValueError(
                        "An uncovered target loses its visible color witness."
                    )
        elif role == 3:
            measured = {}
            for bar in data["bars"]:
                part = bar["part"]
                observed = details["pixels"][part]
                if (
                    not bar["covered"]
                    or len(bar["silver"]) != (2 if part == "upper" else 4)
                    or len(bar["gold"]) != 2
                ):
                    raise ValueError(
                        "The installed carrier lacks its full physical key."
                    )
                for rays in observed["target_rays"]:
                    prefixes = ("Hollow opaque", "Pale closed", "Dark inboard")
                    if len(rays) != 9 or any(
                        not hit.startswith(prefixes) for hit in rays
                    ):
                        raise ValueError(
                            "The supposedly covered color leaves a visible witness."
                        )
                measured.update(zip(bar["colors"], bar["centers"], strict=True))
            unit_distance_table(measured)
            if signed_volume(measured) * signed_volume(reference(state)) <= 0:
                raise ValueError("The covered installation changes signed volume.")
        elif role == 6:
            sockets = data["sockets"]
            if {name for name, row in sockets.items() if row["open"]} != {
                "upper" if upper_socket(state) else "lower"
            }:
                raise ValueError("The corresponding sleeve cap was not fitted.")
        else:
            for label, fr in data["frames"].items():
                points = fr["centers"]
                unit_distance_table(points)
                if signed_volume(points) * signed_volume(frame(label, state)) <= 0:
                    raise ValueError(
                        "Candidate geometry does not realize its signed volume."
                    )
                if (
                    len(fr["supports"]) != 3
                    or len({points[name][2] for name in fr["supports"]}) != 1
                ):
                    raise ValueError("The three supported balls must be co-level.")
                apex = (set(points) - set(fr["supports"])).pop()
                if points[apex][2] <= max(points[name][2] for name in fr["supports"]):
                    raise ValueError(
                        "The unsupported apex must be above the other three balls."
                    )
                for color, hits in details["pixels"][label]["target_rays"].items():
                    if (
                        len(hits) != 9
                        or sum(
                            hit.startswith(f"Frame {label} {color} ball")
                            for hit in hits
                        )
                        < 5
                    ):
                        raise ValueError(
                            "A frame's color identity is too occluded in its native photograph."
                        )
    if not {(r, s) for s in ("base", STATE_TWIN) for r in CORE} <= available:
        raise ValueError("Both primary worlds need the six necessary photographs.")
    return [
        "The scene uses two checked solid marker carriers and four same-size six-distance frame calibrations. All exposed target centers and support planes are recorded in the evaluated scene.",
        "Orthographic cameras keep the orientation of each three-cup support plane when viewed from above. The assembled camera is upright and the foreground cap surface, shaft direction and heights establish a right-away-up frame.",
        "Nine confirmation rays per marker verify the uncovered color features and verify that each mounted marker lies behind its fitted opaque boot. The complete enclosing shell and inset mechanical gasket shield each fixed sphere.",
    ]


def independent_read_check(record: Record, views: dict[int, Record]) -> None:
    for role, which in ((1, "upper_archive"), (2, "lower_archive")):
        bar = views[role]["parts"]["bars"][0]
        if record[which]["index_color"] != bar["colors"][0]:
            raise ValueError("The RGB gold end associates with the wrong color.")
        for t in record[which]["targets"]:
            i = bar["colors"].index(t["color"])
            x, y = views[role]["pixels"][bar["part"]]["centers"][i]
            if abs(x - t["native_center"][0]) > 7 or abs(y - t["native_center"][1]) > 7:
                raise ValueError(
                    "A selected native-pixel center misses its rendered sphere."
                )
    for item in views[3]["parts"]["bars"]:
        part = item["part"]
        relation = record["mount"][part]
        pp = views[3]["pixels"][part]
        ordered = sorted(range(2), key=lambda i: pp["centers"][i][0])
        if ordered[relation["gold_end"]] != 0:
            raise ValueError(
                "The RGB gold index is inconsistent with the installed physical key."
            )
        eye, aim, _ = CAMERAS[3]
        toward = np.array(eye) - np.array(aim)
        toward[2] = 0
        nearest = max(
            range(2), key=lambda i: float(np.array(item["centers"][i]) @ toward)
        )
        if ordered[relation["near_end"]] != nearest:
            raise ValueError(
                "The RGB cap face is inconsistent with the physical depth ordering."
            )
    for role in (4, 5):
        for k, d in views[role]["parts"]["frames"].items():
            observed = record["frames"][k]
            apex = ORDER[observed["order"][-1]]
            if (set(ORDER) - set(d["supports"])) != {apex}:
                raise ValueError(
                    "The photographed supported triangle has the wrong fourth point."
                )
            for b in observed["vertices"]:
                u, v = views[role]["pixels"][k]["centers"][b["color"]]
                if (
                    not b["x"][0] < u < b["x"][1]
                    or not b["y"][0] < 1120 - v < b["y"][1]
                ):
                    raise ValueError(
                        "Independent source bounds miss an evaluated target center."
                    )


def archived(world: Record) -> dict[str, str]:
    if world["authored_layout"] != geometry():
        raise ValueError("The archived case layout changed.")
    return {name: matches(STATES[name]) for name in ("base", "twin")}


def read_socket_and_collars(
    paths: dict[int, Path], views: dict[int, Record], record: Record
) -> None:
    shots = {i: pixels(paths[i]) for i in (4, 5, 6)}
    socket = {}
    cap_margins = {}
    for name, (x, y) in views[6]["pixels"]["sockets"].items():
        a, b = round(x), round(y)
        thresholds = []
        for dx in (-3, 0, 3):
            for dy in (-3, 0, 3):
                patch = shots[6][b + dy - 5 : b + dy + 6, a + dx - 5 : a + dx + 6]
                red, green, blue = patch.mean(axis=(0, 1))
                thresholds.append(min(red - green - 30, red - blue - 40))
        if min(thresholds) <= 0 < max(thresholds):
            raise ValueError(
                f"Socket cap color changes inside the allowed read window: {name}."
            )
        cap_margins[name] = round(min(abs(value) for value in thresholds), 4)
        socket[name] = min(thresholds) > 0
    if sum(socket.values()) != 1:
        raise ValueError(f"Unable to see the only coral cap: {socket}")
    record["upper_socket"] = not socket["upper"]
    record["socket_cap_rgb_margin"] = cap_margins
    record["edge_read"] = {}
    for i in (4, 5):
        picture = shots[i]
        for letter, fr in views[i]["pixels"].items():
            x, y = fr["locator"]
            lo_x, lo_y = round(x) - 19, round(y) - 19
            region = picture[lo_y : lo_y + 39, lo_x : lo_x + 39].astype(float)
            r, g, b = region.transpose(2, 0, 1)
            selected = (r > 1.1 * g) & (g > 1.16 * b) & (r > 86)
            row, col = np.nonzero(selected)
            if len(row) < 35:
                raise ValueError(f"Missing brass locator witness for {letter}.")
            center = lo_x + float(col.mean()), lo_y + float(row.mean())
            points = {
                v["color"]: v["native_center"]
                for v in record["frames"][letter]["vertices"]
            }
            distances = []
            for a, b in combinations(points, 2):
                midpoint = tuple(
                    (u + v) / 2 for u, v in zip(points[a], points[b], strict=True)
                )
                distance = hypot(
                    *(u - v for u, v in zip(midpoint, center, strict=True))
                )
                distances.append((distance, frozenset((a, b))))
            first, second = sorted(distances, key=lambda item: item[0])[:2]
            # The legacy ball centers carry a seven-pixel pad plus three pixels at the collar.
            if first[0] > 21 or second[0] - first[0] <= 29:
                raise ValueError(
                    f"Collar midpoint registration is ambiguous for {letter}: {(first, second)}"
                )
            record["edge_read"][letter] = {
                "colors": sorted(first[1]),
                "upper": first[1] == frozenset(UPPER_EDGE),
                "pixel_margin": second[0] - first[0] - 29,
            }
    if any(
        set(record["edge_read"][k]["colors"]) != set(locating_edge(k)) for k in OPTIONS
    ):
        raise ValueError("A photographic collar lies on a different colored edge.")
    record["chirality_only"] = record["answer"]
    record["answer"] = "".join(
        k
        for k in record["chirality_only"]
        if record["edge_read"][k]["upper"] == record["upper_socket"]
    )


def source(root: Path, _geometry: Record, world: Record) -> Record:
    all_views = {}
    for name, items in original_images(root).items():
        if [i["view"] for i in items] != list(CORE):
            raise ValueError("Require the six necessary photographs in reviewed order.")
        paths = {i["view"]: image_path(root, i["path"]) for i in items}
        record = read_packet(paths)
        capture = {
            row["view"]: row["findings"]
            for row in world["captures"]
            if row["variant"] == name and row["view"] in CORE
        }
        independent_read_check(record, capture)
        read_socket_and_collars(paths, capture, record)
        if record["answer"] != matches(STATES[name]):
            raise ValueError(
                "Read-only source decoding and Euclidean world verification differ."
            )
        all_views[name] = record
    extra = root / "private/control-originals"
    if extra.is_dir():
        for state in CONTROL_STATES[1:]:
            captures = {
                row["findings"]["role"]: row
                for row in world["captures"]
                if row["findings"]["state"] == state
            }
            if set(captures) != set(CORE):
                raise ValueError("A private control needs all six evaluated renders.")
            paths = {i: extra / state / f"{i:02}.png" for i in CORE}
            if any(
                sha(path.read_bytes()) != captures[i]["sha256"]
                for i, path in paths.items()
            ):
                raise ValueError(
                    "A private alternate original changed after its render receipt."
                )
            record = read_packet(paths)
            independent_read_check(record, {i: captures[i]["findings"] for i in CORE})
            read_socket_and_collars(
                paths, {i: captures[i]["findings"] for i in CORE}, record
            )
            if record["answer"] != matches(state):
                raise ValueError(
                    "Alternate RGB does not support its exact surveyed geometry."
                )
            all_views[state] = record
    return {
        "sources": all_views,
        "scope": "Common six labeled distances and arbitrary signed volume in the observed coordinate charts.",
    }


def pack(parts: list[str]) -> str:
    return "⟨" + ", ".join(parts) + "⟩"


def names(parts: list[str]) -> str:
    return "(fun i => #v[" + ", ".join(parts) + "].get i)"


def value(item: tuple[int, ...] | list[int]) -> str:
    return pack(list(map(str, item)))


def canon(positive: bool) -> str:
    tetra = BOX_POS if positive else (BOX_POS[1], BOX_POS[0], *BOX_POS[2:])
    return pack([value(p) for p in tetra])


def bool_text(flag: bool) -> str:
    return "true" if flag else "false"


def volume_positive(label: str | None, state: str) -> bool:
    return signed_volume(reference(state) if label is None else frame(label, state)) > 0


def target(world: str, idx: int, positive: bool) -> str:
    return ("" if positive else "¬ ") + f"chosen {world} {idx}"


def emit_world(
    layout: Record, labels: dict[str, str], _observations: Record
) -> list[str]:
    if layout != DATA:
        raise ValueError("The exact check is bound to a different layout.")
    output = [
        "open PavilionSurvey",
        "set_option maxHeartbeats 4000000",
        "#print axioms PavilionSurvey.crossed_volume_formula",
        "#print axioms PavilionSurvey.level_volume_formula",
        "#print axioms PavilionSurvey.gram_from_distances",
        "#print axioms PavilionSurvey.proper_of_metric_and_sign",
    ]
    for identity, state in STATES.items():
        stem = f"{PREFIX}_{identity}"
        w = f"{stem}_world"
        volume = canon(volume_positive(None, state))
        proposals = names([canon(volume_positive(letter, state)) for letter in OPTIONS])
        edges = names([bool_text(locating_edge(k) == UPPER_EDGE) for k in OPTIONS])
        output.append(
            f"def {w} : World := {pack([volume, proposals, bool_text(upper_socket(state)), edges])}"
        )
        accepted = matches(state)
        if identity in labels and labels[identity] != accepted:
            raise ValueError(
                "The exact label archive no longer matches Euclidean geometry."
            )
        outcomes = []
        members = []
        for i, letter in enumerate(OPTIONS):
            output.append(
                theorem(
                    f"{stem}_distance_{letter.lower()}",
                    f"distances {w}.mount = distances ({w}.frames {i})",
                )
            )
            goal = target(w, i, letter in accepted)
            name = f"{stem}_world_{letter.lower()}"
            if letter in accepted:
                proof = "⟨proper_of_metric_and_sign (by decide) (by decide), by decide⟩"
            elif (locating_edge(letter) == UPPER_EDGE) != upper_socket(state):
                proof = f"fun h => (by decide : {w}.upperSeat ≠ {w}.upperEdge {i}) h.2"
            else:
                proof = "fun h => (improper_of_sign (by decide)) h.1"
            output.append(theorem(name, goal, proof))
            outcomes.append(f"({goal})")
            members.append(name)
        output.append(theorem(f"{stem}_gt", " ∧ ".join(outcomes), pack(members)))
    return output


def patch(value_record: Record) -> str:
    return pack([value(value_record["x"]), value(value_record["y"])])


def frame_photo(rec: Record) -> str:
    patches = [patch(p) for p in rec["ordered_support"]]
    return pack([pack([*patches, bool_text(rec["toward_right"])]), value(rec["order"])])


def mounted_term(record: Record) -> tuple[str, str]:
    tags = {
        (True, True, True, False): ("baseBearings", "baseCross"),
        (True, True, False, True): ("reflectedUpper", "upperCross"),
        (False, False, True, False): ("reflectedLower", "lowerCross"),
    }
    return tags[tuple(record["bearings"])]


def area_and_points(form: Record) -> tuple[int, list[str]]:
    coords = [
        (v["native_center"][0], 1120 - v["native_center"][1])
        for v in form["ordered_support"]
    ]
    (px, py), (qx, qy), (rx, ry) = coords
    area = (qx - px) * (ry - py) - (qy - py) * (rx - px)
    if area <= 0:
        raise ValueError("The reported counterclockwise sequence has nonpositive area.")
    return area, [value([x, y, 0]) for x, y in coords]


def compatibility(data: Record) -> str:
    cross = value([*(1 if flag else -1 for flag in data["bearings"]), 1])
    lines = [
        "by",
        "  constructor",
        f"  · exact ⟨{cross}, ⟨by decide, by decide, by decide, by decide, by decide⟩, ⟨1, 8, by decide, by decide, by decide⟩⟩",
        "  · intro i",
        "    have cases : i.val = 0 ∨ i.val = 1 ∨ i.val = 2 ∨ i.val = 3 := by omega",
        "    rcases cases with h|h|h|h",
    ]
    for index, key in enumerate(OPTIONS):
        area, points = area_and_points(data["frames"][key])
        ps = ", ".join(points)
        lines.extend(
            [
                f"    · have hh : i = {index} := Fin.ext h",
                "      subst i",
                f"      exact ⟨by decide, ⟨{ps}, 1, by decide, by decide, by decide, by decide, ⟨{area}, 16, by decide, by decide, by decide⟩⟩⟩",
            ]
        )
    return "\n".join(lines)


def permutation_proof(order: list[int]) -> str:
    fields = ["f." + "abcd"[position] for position in order]
    statement = f"({pack(fields)} : Four).volume = " + (
        "f.volume" if inversions(order) % 2 == 0 else "-f.volume"
    )
    return (
        "by\n  intro f\n  change "
        + statement
        + "\n  simp only [Four.volume, Vec.sub, det, Int.mul_sub, Int.sub_mul, "
        "Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]\n  omega"
    )


def source_tactic(
    data: Record, index: int, letter: str, permutation: str, ev: str
) -> str:
    ref = data["mount_positive"]
    option = data["frames"][letter]["positive_hand"]
    _, cross = mounted_term(data)
    order = value(data["frames"][letter]["order"])
    if data["edge_read"][letter]["upper"] != data["upper_socket"]:
        return (
            f"by\n  intro w fit yes\n"
            f"  have hbad : {ev}.upperSeat ≠ {ev}.upperEdge {index} := by decide\n"
            f"  have gate := yes.2\n"
            f"  rw [fit.2.1, fit.2.2] at gate\n"
            f"  exact hbad gate"
        )
    mscale = "posScale_pos" if ref else "posScale_neg"
    lines = [
        "by",
        "  intro w fit",
        "  have h := fit.1",
        "  obtain ⟨c, hs, hscale⟩ := h.1",
        f"  have hm := {mscale} hscale ({cross} hs)",
        f"  have hf := observed_positive (by decide) (h.2 {index}).2",
        f"  change 0 < (({order} : Order).apply (w.frames {index})).volume at hf",
        f"  rw [{permutation} (w.frames {index})] at hf",
    ]
    if not option:
        lines.append(f"  have hf' : (w.frames {index}).volume < 0 := by omega")
    hopt = "hf" if option else "hf'"
    if ref == option:
        mul = "Int.mul_pos" if ref else "Int.mul_pos_of_neg_of_neg"
        lines.append(
            f"  refine ⟨proper_of_metric_and_sign (h.2 {index}).1 ({mul} hm {hopt}), ?_⟩"
        )
        lines += ["  rw [fit.2.1, fit.2.2]", "  decide"]
    else:
        mul = "Int.mul_neg_of_pos_of_neg" if ref else "Int.mul_neg_of_neg_of_pos"
        lines += [
            "  intro yes",
            f"  exact (improper_of_sign (Int.le_of_lt ({mul} hm {hopt}))) yes.1",
        ]
    return "\n".join(lines)


def emit_source(
    options: dict[str, str], _labels: dict[str, str], report: Record
) -> list[str]:
    if options != OPTIONS:
        raise ValueError(
            "The four visible options changed without a corresponding proof map."
        )
    lines = []
    for identity, data in report["sources"].items():
        stem = f"{PREFIX}_{identity}"
        e = f"{stem}_evidence"
        w = f"{stem}_world"
        bearings, _ = mounted_term(data)
        photo = names([frame_photo(data["frames"][k]) for k in OPTIONS])
        edges = names([bool_text(data["edge_read"][k]["upper"]) for k in OPTIONS])
        lines.append(
            f"def {e} : Evidence := {pack([bearings, photo, bool_text(data['upper_socket']), edges])}"
        )
        lines.append(
            theorem(
                f"{stem}_orientation_compatible", f"Admits {e} {w}", compatibility(data)
            )
        )
        lines.append(
            theorem(
                f"{stem}_compatible",
                f"FitAdmits {e} {w}",
                f"⟨{stem}_orientation_compatible, by decide, rfl⟩",
            )
        )
        lines.append(
            theorem(
                f"{stem}_inhabited",
                f"∃ w, FitAdmits {e} w",
                pack([w, f"{stem}_compatible"]),
            )
        )
        claims = []
        methods = []
        for i, key in enumerate(OPTIONS):
            form = data["frames"][key]
            code = value(form["order"])
            prefix = "" if inversions(form["order"]) % 2 == 0 else "-"
            perm = f"{stem}_permutation_{key.lower()}"
            lines.append(
                theorem(
                    perm,
                    f"∀ f : Four, (({code} : Order).apply f).volume = {prefix}f.volume",
                    permutation_proof(form["order"]),
                )
            )
            goal = target("w", i, key in data["answer"])
            name = option_name(stem, key)
            lines.append(
                theorem(
                    name,
                    f"∀ w, FitAdmits {e} w → {goal}",
                    source_tactic(data, i, key, perm, e),
                )
            )
            claims.append(f"({goal})")
            methods.append(f"{name} w h")
        lines.append(
            theorem(
                f"{stem}_source",
                f"∀ w, FitAdmits {e} w → " + " ∧ ".join(claims),
                "fun w h => " + pack(methods),
            )
        )
    return lines


RECIPE = Recipe(
    QUERY,
    PREFIX,
    source,
    emit_world,
    check_geometry,
    archived,
    option_proofs=emit_source,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
