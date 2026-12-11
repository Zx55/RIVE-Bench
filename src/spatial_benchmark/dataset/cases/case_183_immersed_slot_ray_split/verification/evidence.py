"""Calibrate the gauge, signed nozzles, and both slots from native RGB centers."""

from itertools import product

from spatial_benchmark.dataset.authoring.service_scene import point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import signed_interval
from spatial_benchmark.dataset.cases.case_183_immersed_slot_ray_split.layout import (
    LETTERS,
    NEAR_DEPTH,
    OUTER_DEPTH,
    S,
    SHALLOW,
    STEEP,
    answer,
)

PIXEL_RADIUS = 3
Band = tuple[float, float]
CALIBRATIONS = {"shallow": SHALLOW, "steep": STEEP}


def band(values: list[float]) -> Band:
    return min(values), max(values)


def pixels(shot: Record, keys: tuple[str, str], axis: int) -> Band:
    a, b = (point(shot, k)[axis] for k in keys)
    return b - a - 2 * PIXEL_RADIUS, b - a + 2 * PIXEL_RADIUS


def ratio(numerator: Band, denominator: Band) -> Band:
    if denominator[0] <= 0:
        raise ValueError("The signed ruler must project forward.")
    return band([a / b for a, b in product(numerator, denominator)])


def chord(shot: Record, keys: tuple[str, str]) -> Band:
    return ratio(pixels(shot, keys, 0), pixels(shot, keys, 1))


def measured(
    shot: Record,
    field: str,
    endpoints: tuple[str, str],
    span: int,
    *,
    origin: int = 0,
    axis: int = 0,
) -> Band:
    p, a, b = (point(shot, k)[axis] for k in (field, *endpoints))
    low, high = signed_interval(p, a, b, span, PIXEL_RADIUS)
    return low + origin, high + origin


def integer(values: Band) -> int:
    value = round(sum(values) / 2)
    if not value - 0.5 < values[0] <= values[1] < value + 0.5:
        raise ValueError(f"Ambiguous registered tick: {values}.")
    return value


def gauge_depth(gauge: Record) -> Band:
    latch = point(gauge, "union")[0]
    lines = sorted((abs(point(gauge, f"line{i}")[0] - latch), i) for i in range(2))
    if lines[1][0] - lines[0][0] <= 4 * PIXEL_RADIUS:
        raise ValueError("The live gauge return does not determine a unique column.")
    return measured(
        gauge,
        f"line{lines[0][1]}",
        ("depthTop", "depthBottom"),
        OUTER_DEPTH,
        axis=1,
    )


def measurements(
    evidence: Record,
) -> tuple[dict[str, Band], dict[str, Band], dict[str, int]]:
    nozzles, rail, gauge, bottom = (evidence[str(i)] for i in range(1, 5))
    bands = {"air": gauge_depth(gauge)}
    aims = {}
    for c in LETTERS:
        k = "entry" + c
        bands[k] = measured(nozzles, k, ("scale_left", "scale_right"), 48)
        lower, upper = chord(nozzles, ("tail" + c, k))
        if -1.5 < lower <= upper < 0 or 0 < lower <= upper < 1.5:
            mode = 1
        elif lower > 1.5 or upper < -1.5:
            mode = 2
        else:
            raise ValueError(f"Ambiguous nozzle incidence direction: {c}.")
        aims["aim" + c] = mode if lower > 0 else -mode
    for k in ("baffleLo", "baffleHi"):
        bands[k] = measured(nozzles, k, ("scale_left", "scale_right"), 48)
    for k in ("outerLo", "outerHi"):
        bands[k] = measured(bottom, k, ("outer_left", "outer_right"), 20, origin=12)

    near_depth = tuple(
        x * 48
        for x in ratio(
            pixels(nozzles, ("entryA", "baffleLo"), 1),
            pixels(nozzles, ("scale_left", "scale_right"), 0),
        )
    )
    if integer(near_depth) != NEAR_DEPTH:
        raise ValueError("The baffle is at the wrong registered depth.")
    bands["baffleDepth"] = near_depth

    ratios = {}
    for mode, exact in CALIBRATIONS.items():
        for medium, (run, drop) in zip(
            ("Air", "Wet"), (exact[:2], exact[2:]), strict=True
        ):
            key = mode + medium
            limits = chord(rail, (key + "Start", key + "End"))
            if not limits[0] < run / drop < limits[1]:
                raise ValueError(
                    f"The scribed {key} ray disagrees with its engraved run and drop."
                )
            ratios[key] = limits
    return bands, ratios, aims


def exact_values(bands: dict[str, Band], aims: dict[str, int]) -> dict[str, int]:
    values = {k: integer(v) for k, v in bands.items() if k != "baffleDepth"} | aims
    for mode, exact in CALIBRATIONS.items():
        for suffix, value in zip(
            ("AirRun", "AirDrop", "WetRun", "WetDrop"), exact, strict=True
        ):
            values[mode + suffix] = value
    return values


def decode(evidence: Record) -> dict[str, int]:
    bands, _, aims = measurements(evidence)
    return exact_values(bands, aims)


def signed(limits: Band, aim: int) -> Band:
    return limits if aim > 0 else (-limits[1], -limits[0])


def safety(
    bands: dict[str, Band], ratios: dict[str, Band], aims: dict[str, int]
) -> Record:
    # Check the ray at both faces of each finite panel. The outer plane's
    # exact depth is registered on the visible scale. The baffle is read
    # independently relative to the nozzle entry height.
    limits = {}
    half_thickness = 0.14 / S / 2
    for c in LETTERS:
        aim = aims["aim" + c]
        scope = "shallow" if abs(aim) == 1 else "steep"
        incidence, refracted = (
            signed(ratios[scope + side], aim) for side in ("Air", "Wet")
        )
        limits[c] = {}
        for gate, endpoint in (
            ("baffle", bands["baffleDepth"]),
            ("outer", (OUTER_DEPTH, OUTER_DEPTH)),
        ):
            depth = (endpoint[0] - half_thickness, endpoint[1] + half_thickness)
            bounds = band(
                [
                    entry + dry * a + (target - dry) * w
                    for entry, dry, target, a, w in product(
                        bands["entry" + c],
                        bands["air"],
                        depth,
                        incidence,
                        refracted,
                    )
                ]
            )
            lo, hi = (bands[gate + edge] for edge in ("Lo", "Hi"))
            limits[c][gate] = {
                "crossing": list(bounds),
                "fit_margin": min(bounds[0] - lo[1], hi[0] - bounds[1]),
                "block_margin": max(lo[0] - bounds[1], bounds[0] - hi[1]),
            }
    return limits


def audit(evidence: Record) -> Record:
    bands, ratios, aims = measurements(evidence)
    key = answer(exact_values(bands, aims))
    margins = safety(bands, ratios, aims)
    for c in LETTERS:
        tested = tuple(margins[c].values())
        if c in key and min(r["fit_margin"] for r in tested) <= 0:
            raise ValueError(f"Marking uncertainty could block nozzle {c}: {tested}")
        if c not in key and max(r["block_margin"] for r in tested) <= 0:
            raise ValueError(f"Marking uncertainty could admit nozzle {c}: {tested}")
    return {
        "decoded_tick_bounds": {k: list(v) for k, v in bands.items()},
        "decoded_slope_bounds": {k: list(v) for k, v in ratios.items()},
        "gate_margins": margins,
    }
