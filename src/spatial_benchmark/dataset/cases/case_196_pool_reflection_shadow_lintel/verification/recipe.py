"""Read actual optical evidence, reconstruct its intersection, and bind all screen faces."""

from fractions import Fraction
from itertools import product
from pathlib import Path

import numpy as np

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.verification.evidence.optical.bounds import Band, greatest, least
from spatial_benchmark.verification.evidence.optical.certificates import (
    check_layout,
    finite_verdict_lines,
    labels,
    theorem,
    with_bounds,
)
from spatial_benchmark.verification.evidence.optical.pixels import (
    axis_at,
    center,
    hue,
    rgb,
)
from spatial_benchmark.verification.recipe import Recipe

from ..layout import CASE_ID

UNIT = 1000


def orange(image):
    r, g, b = image.transpose(2, 0, 1)
    return (r > g + 26) & (g > b + 22) & (r > 148)


def shadow_center(image, hint, half_span):
    x, y = map(round, hint)
    x0, x1 = x - half_span, x + half_span + 1
    y0, y1 = y - 55, y + 56
    frame = image[y0:y1, x0:x1].mean(axis=-1)
    floor = np.quantile(frame, 0.92)
    dark = np.quantile(frame, 0.07)
    if floor - dark < 35:
        raise ValueError(
            "The original cast shadow does not separate from the receiving floor."
        )
    shadow = frame < (floor + dark) / 2
    counts = shadow.sum(axis=0)
    dark_body = np.flatnonzero(counts > 0.83 * counts.max())
    if len(dark_body) < 7:
        raise ValueError("The shadow silhouette's two edges cannot be read.")
    return Fraction(int(dark_body[0] + dark_body[-1]) + 2 * x0, 2)


def ray_band(e, q, shadow, k, face, ystart):
    # For these positive directional intervals, terminal y and z are ratio-affine
    # in each primary measurement with the others fixed, hence enclosed by corners.
    y_values = []
    z_values = []
    for eye, water, cast, slope, depth, station in product(
        *((b.lo, b.hi) for b in (e, q, shadow, k, face, ystart))
    ):
        x = water * (cast + slope * eye) / (water + slope * eye)
        z = eye * (cast - water) / (water + slope * eye)
        y_values.append((1 - depth / x) * station)
        z_values.append(Fraction(18, 10) + depth / x * (z - Fraction(18, 10)))
    return Band(min(y_values), max(y_values)), Band(min(z_values), max(z_values))


def source(root: Path, layout: Record, world: Record) -> Record:
    registered = {c["sha256"]: c["findings"]["marks_px"] for c in world["captures"]}

    def read(
        root: Path, photos: list[Record], _layout: Record
    ) -> tuple[Record, dict[str, Band]]:
        face = {
            "y0": "blue",
            "y1": "amber",
            "z0": "blue",
            "z1": "amber",
            "w00": "teal",
            "w01": "rust",
        }
        keys = (
            {"near": "blue", "center": "teal", "far": "amber"},
            {"x0": "blue", "x1": "amber", "post": "teal"},
            face,
            face | {"w10": "teal", "w11": "rust"},
            {
                "x0": "blue",
                "x1": "amber",
                "y0": "blue",
                "y1": "amber",
                "near0": "teal",
                "near1": "rust",
                "far0": "teal",
                "far1": "rust",
            }
            | dict(zip("ABCD", ("teal", "rust", "purple", "amber"), strict=True)),
        )
        frames = []
        for item, mask in zip(photos, keys, strict=True):
            im = rgb(root / item["path"])
            here = registered[item["sha256"]]
            readings = {
                k: center(im, here[k], (20, 20), hue(c)) for k, c in mask.items()
            }
            role = item["view"]
            if role == 1:
                readings["reflection"] = center(
                    im, here["reflection"], (55, 49), orange
                )
            if role == 2:
                readings["post_end"] = (
                    shadow_center(im, here["post_end"], 29),
                    Fraction(0),
                )
                readings["pendant_shadow"] = (
                    shadow_center(im, here["pendant_shadow"], 68),
                    Fraction(0),
                )
            frames.append(readings)

        p = frames[0]
        reads = [
            axis_at(
                p["reflection"][1],
                p["center"][1],
                p[n][1],
                Fraction(32, 10),
                Fraction(x),
                3,
                target_extra=4,
            )
            for n, x in (("near", "2.65"), ("far", "3.75"))
        ]
        q = Band(min(b.lo for b in reads), max(b.hi for b in reads)) + Band.around(
            0, Fraction(1, 40)
        )
        e = Band.around(Fraction(24, 10))
        p = frames[1]
        xx = [p[k][0] for k in ("x0", "x1")]
        post = axis_at(p["post"][0], *xx, 9, 16, 3)
        tip = axis_at(p["post_end"][0], *xx, 9, 16, 3, target_extra=3)
        k = (tip - post) / Band.around(2)
        cast = axis_at(p["pendant_shadow"][0], *xx, 9, 16, 3, target_extra=4)
        windows = []
        for p, pane_count in zip(frames[2:4], (1, 2), strict=True):
            for i in range(pane_count):
                ends = [p[f"w{i}{j}"] for j in range(2)]
                ys = [axis_at(v[0], p["y0"][0], p["y1"][0], -4, 4, 3) for v in ends]
                zs = [
                    axis_at(
                        v[1],
                        p["z0"][1],
                        p["z1"][1],
                        Fraction("1.86"),
                        Fraction("3.6"),
                        3,
                    )
                    for v in ends
                ]
                windows.append((ys[0], ys[1], zs[0], zs[1]))
        p = frames[4]
        panels = [
            [
                axis_at(p[name + str(j)][1], p["x0"][1], p["x1"][1], 0, 5, 3)
                for j in range(2)
            ]
            for name in ("near", "far")
        ]
        positions = {
            c: axis_at(p[c][0], p["y0"][0], p["y1"][0], -4, Fraction("4.5"), 3)
            for c in "ABCD"
        }
        result = {}
        optic = {}
        for c, y0 in positions.items():
            tests = []
            for window, faces in zip(
                windows, (panels[0], panels[1], panels[1]), strict=True
            ):
                lo, hi, bot, top = window
                section = [ray_band(e, q, cast, k, face, y0) for face in faces]
                tests.append(
                    least(
                        *(least(y - lo, hi - y, z - bot, top - z) for y, z in section)
                    )
                )
            optic[c] = [t.values() for t in tests]
            result[c] = least(tests[0], greatest(*tests[1:]))
        obs = {
            "reflected_hit": q.values(),
            "camera_eye": e.values(),
            "shadow": cast.values(),
            "sun_run_per_height": k.values(),
            "window_edges": [[b.values() for b in w] for w in windows],
            "panel_faces": [[b.values() for b in w] for w in panels],
            "eye_laterals": {c: b.values() for c, b in positions.items()},
            "three_gate_margins": optic,
            "pixel_allowance": 3,
        }
        return obs, result

    return with_bounds(root, layout, world, read, UNIT)


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    lines = ["open PoolSightline"]
    for v, w in layout["worlds"].items():
        folder = ", ".join(
            str(w[key])
            for key in (
                "camera_height",
                "reflection",
                "sun_slope",
                "shadow",
                "eye_height",
                "eyes",
                "panels",
                "windows",
            )
        )
        name = f"{CASE_ID}_{v}_world"
        lines.append(f"def {name} : Layout := ⟨{folder}⟩")
        lines.append(theorem(f"both_indirect_loci_agree_{v}", f"consistent {name}"))
        lines.append(
            theorem(
                f"physical_water_ray_passes_under_screens_{v}", f"belowScreens {name}"
            )
        )
    a, b = (f"{CASE_ID}_{v}_world" for v in ("base", "twin"))
    lines.append(
        theorem(
            "near_or_far_alone_is_wrong",
            f"nearOnly {a} = [1,2,3] ∧ farOnly {a} = [0,1] ∧ decisionSet {a} = [1]",
        )
    )
    lines.append(
        theorem(
            "same_water_read_different_shadow",
            f"{a}.q = {b}.q ∧ decisionSet {a} ≠ decisionSet {b}",
        )
    )
    return lines + finite_verdict_lines(CASE_ID, "margin", answers, evidence)


RECIPE = Recipe(
    CASE_ID,
    CASE_ID,
    source,
    proofs,
    check_layout,
    labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
