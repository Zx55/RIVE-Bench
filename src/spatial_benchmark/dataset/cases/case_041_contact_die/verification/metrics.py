"""Certificates connecting RGB contact bands, signed pose and authored worlds."""

from itertools import permutations
from math import sqrt

from spatial_benchmark.dataset.cases.case_041_contact_die.geometry import (
    fitted_probes,
    result,
)
from .rgb import OPTIONS, SCALE

FACES = ("xn", "xp", "yn", "yp")
FACE_NORMALS = ((0, -1), (0, 1), (1, -1), (1, 1), (2, -1), (2, 1))


def pose_picks(frame):
    return [
        next(
            (world_axis, frame[world_axis][body_axis] < 0)
            for world_axis in range(3)
            if frame[world_axis][body_axis]
        )
        for body_axis in range(3)
    ]


def body_box(probe, picks):
    def map_band(axis, neg):
        lo, hi = probe["coord"][axis]
        return [-hi, -lo] if neg else [lo, hi]

    return probe | {"coord": [map_band(axis, neg) for axis, neg in picks]}


def option_face(option, picks):
    measured_normal = 2 if option in "AB" else 0
    body_axis, neg = next(
        (a, n) for a, (w, n) in enumerate(picks) if w == measured_normal
    )
    if body_axis == 2:
        raise ValueError("The active pose requires an unobserved roof/bottom face.")
    return 2 * body_axis + (0 if neg else 1)


def linkages(reading):
    pads = [r["members"] for r in (reading["start"][name] for name in FACES)]
    probes = [reading["probes"][o] for o in OPTIONS]
    chosen = pose_picks(reading["frame"])
    for name, values in [
        *zip(FACES, pads, strict=True),
        *zip(OPTIONS, [[p] for p in probes], strict=True),
    ]:
        for x in values:
            if x["radius"][0] <= 0 or any(
                max(map(abs, row)) + x["radius"][1] >= 30000
                for n, row in enumerate(x["coord"])
                if n != x["axis"]
            ):
                raise ValueError(f"{name} edge reach is ambiguous.")
    answers = {}
    for letter, probe in zip(OPTIONS, probes, strict=True):
        i = option_face(letter, chosen)
        p = body_box(probe, chosen)
        cert = []
        for j, d in enumerate(pads[i]):
            bands = [
                (a[0] - b[1], a[1] - b[0])
                for a, b in zip(p["coord"], d["coord"], strict=True)
            ]
            lower = sum(max(lo, -hi, 0) ** 2 for lo, hi in bands)
            upper = sum(max(-lo, hi, 0) ** 2 for lo, hi in bands)
            rlo, rhi = [x + y for x, y in zip(p["radius"], d["radius"], strict=True)]
            near = upper <= rlo * rlo
            far = lower > rhi * rhi
            cert.append(
                {
                    "pad": j,
                    "near": near,
                    "far": far,
                    "center_distance_mm": [
                        round(sqrt(lower) / SCALE, 4),
                        round(sqrt(upper) / SCALE, 4),
                    ],
                    "overlap_radius_mm": [rlo / SCALE, rhi / SCALE],
                }
            )
        suspect = [m["pad"] for m in cert if m["near"]]
        if not suspect and not all(m["far"] for m in cert):
            raise ValueError(f"Answer {letter} varies across the RGB intervals.")
        answers[letter] = {
            "face": i,
            "touches": bool(suspect),
            "witness": suspect[0] if suspect else None,
            "tests": cert,
        }
    return {
        "answer": "".join(k for k, x in answers.items() if x["touches"]),
        "answers": answers,
        "face_boxes": pads,
        "picks": [list(x) for x in chosen],
    }


def exact_world(node, dimensions, reading=None):
    """Create exact contact charts and align member order by an independent proximity match."""
    config = node | {
        k: dimensions[k] for k in ("die_half_width", "pad_radius", "probe_radius")
    }
    solved = result(config)
    mounted = fitted_probes(config)
    trace = []
    previous = 0
    for step in solved["route"]:
        previous += 1 if step == "E" else 4
        trace.append(previous)
    half = dimensions["die_half_width"]
    unit = dimensions["units_mm"] * SCALE
    probe_r = round(dimensions["probe_radius"] * unit)
    pad_r = round(dimensions["pad_radius"] * unit)
    all_pads = []
    for i, (axis, sign) in enumerate(FACE_NORMALS):
        pads = [list(p) for p in node["copper"] if p[axis] == sign * half]
        if reading and i < 4:
            measured = reading["face_boxes"][i]
            if len(pads) != len(measured):
                raise ValueError(
                    "The visible brass inventory differs from the exact world."
                )

            def match(candidate):
                return sum(
                    sum(
                        (v * unit - (lo + hi) / 2) ** 2
                        for v, (lo, hi) in zip(p, row["coord"], strict=True)
                    )
                    for p, row in zip(candidate, measured, strict=True)
                )

            pads = list(min(permutations(pads), key=match))
        all_pads.append(
            [{"coord": [k * unit for k in p], "radius": pad_r} for p in pads]
        )
    return {
        "trace": trace,
        "probes": [
            {"coord": [k * unit for k in mounted[o]], "radius": probe_r}
            for o in OPTIONS
        ],
        "pads": all_pads,
        "answer": solved["answer"],
    }
