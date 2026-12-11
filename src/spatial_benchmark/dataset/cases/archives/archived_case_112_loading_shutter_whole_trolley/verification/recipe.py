"""Independently recover cam clock phase, selected nose timing, and transit length."""

from itertools import product
from math import atan2, ceil, floor, pi
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
    signed_interval,
)
from spatial_benchmark.verification.lean.bounded_options import option_certificates
from spatial_benchmark.verification.recipe import Recipe

from ..layout import FIELDS, QUERY, SPEED

PREFIX = "service_shutter"
PIXELS = 2.0
PERIOD = 16000


def polar(shot: Record, kind: str, name: str) -> tuple[int, int]:
    x, y = point(shot, kind + "Center")
    u, v = point(shot, kind + "Zero")
    p, q = point(shot, name)

    def displacement(values: tuple[float, ...]) -> float:
        cx, cy, rx, ry, hx, hy = values
        theta = (atan2(cy - hy, hx - cx) - atan2(cy - ry, rx - cx)) % (2 * pi)
        return theta * PERIOD / (2 * pi)

    boxes = [(n - PIXELS, n + PIXELS) for n in (x, y, u, v, p, q)]
    ms = [displacement(seq) for seq in product(*boxes)]
    if max(ms) - min(ms) > 300:
        raise ValueError(
            "Clock mark admits an angular wrap or exceeds the readable pitch."
        )
    return floor(min(ms)), ceil(max(ms))


def read(root: Path, geometry: Record, world: Record) -> Record:
    output = {}
    for variant, images in observations(root, geometry, world, 3).items():
        vehicle, gate, starts = (images[k] for k in ("1", "2", "4"))
        a, b, c, d = (
            point(vehicle, key)[0] for key in ("tail", "nose", "pitch0", "pitch1")
        )
        to = signed_interval(b, a, a + (d - c), 1000, PIXELS * 1.5)
        transit = [floor(to[0] * 1000 / SPEED), ceil(to[1] * 1000 / SPEED)]
        bounds = {
            **{key: polar(gate, "CAM", key) for key in FIELDS[:2]},
            **{key: polar(starts, "ARRIVAL", key) for key in FIELDS[2:-1]},
            "transit": transit,
        }
        output[variant] = {
            "bounds": {key: list(value) for key, value in bounds.items()},
            "images": images,
            "feature_tolerance_px": PIXELS,
            "meter_pitch_mm": 1000,
        }
    return output


def proofs(geometry: Record, answers: dict[str, str], source: Record) -> list[str]:
    result = ["open ServiceShutter"]
    for variant, key in answers.items():
        result.extend(
            option_certificates(
                f"{PREFIX}_{variant}",
                FIELDS,
                geometry["worlds"][variant]["witness"],
                {name: tuple(span) for name, span in source[variant]["bounds"].items()},
                key,
            )
        )
    return result


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
)
