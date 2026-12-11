"""Replay the native CAD and check the actual mesh rays without rendering."""

import argparse
from pathlib import Path
from typing import Any

import bpy
from mathutils import Vector

from spatial_benchmark.dataset.artifacts import write_json
from spatial_benchmark.dataset.authoring.spec import RenderRequest
from spatial_benchmark.dataset.cases.case_022_rainwater_court.case import CASE
from spatial_benchmark.dataset.cases.case_022_rainwater_court.layout import (
    RECEIVER_VENT,
    RIM_RADIUS,
    ROOMS,
    SOURCE_VENT,
    SUPPLY_X,
    WORLDS,
    World,
    conduit,
    geometry,
    plate_curve,
)
from spatial_benchmark.dataset.cases.case_022_rainwater_court.render import assemble


def visible(
    scene: bpy.types.Scene, dg: Any, x: float, z: float, passing: tuple[str, ...] = ()
) -> str:
    start = Vector((x, -8, z))
    d = Vector((0, 1, 0))
    for _ in range(12):
        hit, location, _, _, obj, _ = scene.ray_cast(dg, start, d, distance=14)
        if not hit:
            return ""
        if not any(tag in obj.name for tag in passing):
            return obj.name
        start = location + 0.0001 * d
    raise ValueError("Transparent layers prevent a finite direct witness.")


def vent_checks(scene: bpy.types.Scene, dg: Any, world: World) -> dict[str, int]:
    upper, lower = world.upper / 1000, world.lower / 1000
    vents = {
        "red": (SUPPLY_X[0], upper, SOURCE_VENT, 1.19),
        "cream": (SUPPLY_X[1], upper, SOURCE_VENT, 1.19),
        "arbor": (ROOMS[5], lower, RECEIVER_VENT, 2.86),
        "potting": (ROOMS[6], lower, RECEIVER_VENT, 2.86),
    }
    result = {}
    for name, (x, floor, top, width) in vents.items():
        p = x + width / 2 - 0.176
        height = floor + top / 1000
        path = [
            Vector((p, 0.018, height - 0.245)),
            Vector((p, 0.018, height - 0.025)),
            Vector((p, 0.000, height)),
            Vector((p, -0.22, height)),
        ]
        for start, finish in zip(path[:-1], path[1:], strict=True):
            direction = finish - start
            hit, _, _, _, obj, _ = scene.ray_cast(
                dg, start, direction.normalized(), distance=direction.length
            )
            if hit:
                raise ValueError(f"{name} atmospheric vent obstructed by {obj.name}.")
        result[name] = len(path) - 1
    return result


def survey(name: str, w: World, output: Path) -> dict[str, Any]:
    scene, fluids, caps, cues, _ = assemble(
        w, RenderRequest(output, "dressed", extra_clutter=True), CASE.presets["dressed"]
    )
    scene.objects["Crossing inspection cover"].hide_set(True)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    vents = vent_checks(scene, dg, w)
    slots = {}
    for key, (x, _, z) in cues[1]["waterlines"].items():
        below = visible(scene, dg, x, z - 0.016, ("clear sight tube front",))
        above = visible(scene, dg, x, z + 0.016, ("clear sight tube front",))
        if "visible sight tube water" not in below or "sight-tube backing" not in above:
            raise ValueError(f"{name} sight tube at {key}: {below} / {above}.")
        slots[key] = [below, above]
    stations = {}
    for stage in range(3):
        front = int(stage == 1 and w.middle_inlets_reversed)
        source = next(i for i in range(2) if w.route(i)[stage] == front)
        path = plate_curve(stage, front, w)
        hits = [visible(scene, dg, path[j][0], path[j][2]) for j in range(42, 284, 16)]
        if not all(hit == f"Continuous circuit {source + 1}" for hit in hits):
            raise ValueError(
                f"{name} wrong lip or crossing witness at {stage + 1}: {hits}."
            )
        tag_hits = {
            key: visible(scene, dg, x, z)
            for key, (x, _, z) in cues[stage + 2]["tags"].items()
        }
        if any(
            not hit.startswith(f"{key} physical colored pipe tag")
            for key, hit in tag_hits.items()
        ):
            raise ValueError(f"{name} has an obscured native pipe ring: {tag_hits}.")
        stations[str(stage + 1)] = {
            "rays": len(hits),
            "continuous_circuit": source + 1,
            "tags": tag_hits,
        }
    cylinders = []
    for i in range(2):
        line = conduit(w, i)[0]
        low_x, high_x = ROOMS[4] - 2.575 - 0.022, ROOMS[4] + 2.575 + 0.022
        under_facade = line[(line[:, 0] >= low_x) & (line[:, 0] <= high_x)]
        if (min(under_facade[:, 1]) - 0.022) < -0.14 or not all(
            visible(scene, dg, x, z) == "Continuous opaque terrace facade"
            or "Continuous circuit" not in visible(scene, dg, x, z)
            for x, _, z in under_facade[::9]
        ):
            raise ValueError(f"{name} has exposed connector in terrace survey.")
        line_of_sight = []
        for start, finish in zip(line[:-1], line[1:], strict=True):
            origin, target = Vector(start), Vector(finish)
            direction = target - origin
            hit, _, _, _, obj, _ = scene.ray_cast(
                dg, origin, direction.normalized(), distance=direction.length * 0.998
            )
            if (
                hit
                and "rainwater" not in obj.name
                and obj.name != f"Continuous circuit {i + 1}"
            ):
                line_of_sight.append(obj.name)
        if line_of_sight:
            raise ValueError(
                f"{name} blocks circuit {i + 1} at {sorted(set(line_of_sight))}."
            )
        cylinders.append(
            {
                "tested_axis_segments": len(line) - 1,
                "facade_path_check_points": len(under_facade[::9]),
            }
        )
    drain = {}
    for role in (6, 7):
        for letter, (x, _, rim) in cues[role]["mouth_rims"].items():
            occupied = visible(scene, dg, x, rim - RIM_RADIUS)
            if occupied != f"Mouth {letter} operating cover":
                raise ValueError(f"{name} uncapped live mouth {letter}: {occupied}.")
    for obj in (*fluids, *caps):
        obj.hide_set(True)
        obj.hide_render = True
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for role in (6, 7):
        for letter, (x, _, rim) in cues[role]["mouth_rims"].items():
            open_hits = [
                visible(scene, dg, x + shift, rim - RIM_RADIUS)
                for shift in (-0.10, 0, 0.10)
            ]
            top = visible(scene, dg, x, rim - 0.009)
            closed = visible(scene, dg, x, rim + 0.010)
            if (
                set(open_hits + [top]) != {f"Mouth {letter} dark interior"}
                or closed != f"Mouth {letter} inner wall"
            ):
                raise ValueError(
                    f"{name} occluded aperture {letter}: {open_hits}, {top}, {closed}."
                )
            drain[letter] = [open_hits, top, closed]
    return {
        "open_atmospheric_vents": vents,
        "sight_tubes": slots,
        "foreground_stripes": stations,
        "circuit_center_checks": cylinders,
        "original_maintained_mouth_rims": drain,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--base-only", action="store_true")
    args = parser.parse_args()
    results = {}
    for name, w in WORLDS.items():
        if args.base_only and name != "base":
            continue
        results[name] = survey(name, w, args.output.parent)
        print(name, "mesh checks pass", flush=True)
    write_json(args.output, {"geometry": geometry(), "states": results})


if __name__ == "__main__":
    main()
