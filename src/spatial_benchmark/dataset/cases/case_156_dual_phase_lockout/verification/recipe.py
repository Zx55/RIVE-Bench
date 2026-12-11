"""Combine signed RGB index bounds with independently observed contact windows."""

from itertools import product
from math import atan2, ceil, floor, pi
from pathlib import Path

from spatial_benchmark.dataset.authoring.service_scene import observations, point
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    check_geometry,
    signed_interval,
)
from spatial_benchmark.verification.lean.bounded_options import BoundedReading
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.lean.terms import integer, theorem
from spatial_benchmark.verification.recipe import Recipe

from ..layout import (
    EVENTS,
    FIELDS,
    LOCK_RATE,
    OPTIONS,
    PERIOD,
    QUERY,
    SCALE,
    STATE_FIELDS,
    STRIKER_RATE,
    fields,
    phase_gap,
    trial_state,
)

PREFIX = "dual_lockout"
PIXELS = 1.5


def angular(image: Record, name: str, *, centered: bool = False) -> BoundedReading:
    """Compare the index to its own physical zero, keeping the signed direction."""
    a, b, k = (point(image, name + suffix) for suffix in ("Center", "Zero", "Index"))

    def pitch(values: tuple[float, ...]) -> float:
        x, y, a, b, c, d = values
        return (atan2(y - d, c - x) - atan2(y - b, a - x)) * PERIOD * SCALE / (2 * pi)

    zero_read = pitch((*a, *b, *k))
    modulus = PERIOD * SCALE
    shift = (zero_read + modulus / 2) // modulus if centered else zero_read // modulus
    reference = zero_read - shift * modulus
    raw = [
        (pitch(sample) - reference + modulus / 2) % modulus - modulus / 2 + reference
        for sample in product(*[(v - PIXELS, v + PIXELS) for v in (*a, *b, *k)])
    ]
    if max(raw) - min(raw) > 500:
        raise ValueError(f"The physical {name} pitch is not sufficiently resolved.")
    return floor(min(raw)), ceil(max(raw))


def clock(image: Record, marker: str, zero: str, end: str) -> BoundedReading:
    nums = [point(image, name)[0] for name in (marker, zero, end)]
    lo, hi = signed_interval(*nums, 48000, PIXELS)
    return floor(lo), ceil(hi)


def distance_bounds(span: BoundedReading) -> BoundedReading:
    """A wrapped distance is linear between all half-turn detents."""
    lo, hi = span
    half = PERIOD * SCALE // 2
    extrema = [lo, hi, *(n * half for n in range(lo // half + 1, hi // half + 1))]
    return min(map(phase_gap, extrema)), max(map(phase_gap, extrema))


def subtract(a: BoundedReading, b: BoundedReading, shift: int = 0) -> BoundedReading:
    return a[0] - b[1] + shift, a[1] - b[0] + shift


def margin(
    t: BoundedReading,
    start: BoundedReading,
    end: BoundedReading,
    stop: BoundedReading,
    front: BoundedReading,
    rear: BoundedReading,
    fit: BoundedReading,
) -> list[BoundedReading]:
    rotated = (LOCK_RATE * t[0], LOCK_RATE * t[1])
    d0 = distance_bounds(subtract(rotated, front))
    d1 = distance_bounds(subtract(subtract(rotated, rear), fit))
    windows = (subtract(t, start, 1), subtract(end, t, 1), subtract(stop, t))
    return [*windows, (d0[0] - SCALE, d0[1] - SCALE), (d1[0] - SCALE, d1[1] - SCALE)]


def observed_gate(
    raw: dict[str, BoundedReading], letter: str, event: int
) -> tuple[BoundedReading, Record]:
    strike, start, end, front, rear = (
        raw[letter + suffix] for suffix in ("strike", "open", "close", "front", "rear")
    )
    shift = event * PERIOD * SCALE // STRIKER_RATE
    t = (strike[0] // STRIKER_RATE + shift, ceil(strike[1] / STRIKER_RATE) + shift)
    comparison = margin(t, start, end, raw["stop"], front, rear, raw["rearFit"])
    limits = min(a for a, _ in comparison), min(b for _, b in comparison)
    if limits[0] <= 0 < limits[1]:
        raise ValueError(f"{letter}, strike {event}: a guard sign remains unresolved.")
    return limits, {
        "event_time_milli_ticks": list(t),
        "component_margins": [list(v) for v in comparison],
    }


def read(root: Path, geometry: Record, world: Record) -> Record:
    result = {}
    for variant, images in observations(root, geometry, world, 4).items():
        drive, indexes, windows, spline = (images[k] for k in ("1", "2", "4", "5"))
        rates = {name: angular(drive, name) for name in ("SRate", "FRate", "RRate")}
        for key, rate in zip(rates, (STRIKER_RATE, LOCK_RATE, LOCK_RATE), strict=True):
            a, b = rates[key]
            if not (rate - 0.5) * SCALE < a <= rate * SCALE <= b < (rate + 0.5) * SCALE:
                raise ValueError("A transmission pitch count is unresolved.")
        raw = {
            "stop": clock(drive, "closeStop", "stopZero", "stop48"),
            "rearFit": angular(spline, "Fit", centered=True),
        }
        bounds, gates = {}, {}
        for letter in OPTIONS:
            for field, suffix in (
                ("strike", "Strike"),
                ("front", "Front"),
                ("rear", "Rear"),
            ):
                raw[letter + field] = angular(indexes, letter + suffix)
            for field in ("open", "close"):
                raw[letter + field] = clock(
                    windows, field + letter, "trayZero", "tray48"
                )
            lo, hi = raw[letter + "strike"]
            if not 0 < lo <= hi < PERIOD * SCALE or not raw["stop"][1] < 48000:
                raise ValueError(
                    "The rendered schedule lacks a complete finite cycle bound."
                )
            for event in range(EVENTS):
                key = f"g{letter}{event}"
                bounds[key], gates[key] = observed_gate(raw, letter, event)
        result[variant] = {
            "bounds": {key: list(v) for key, v in bounds.items()},
            "images": images,
            "raw_pitch_and_contact_bounds": {key: list(v) for key, v in raw.items()},
            "each_strike": gates,
            "physical_pitch_rates": {key: list(v) for key, v in rates.items()},
            "pixel_read_radius": PIXELS,
        }
    return result


def proofs(geometry: Record, labels: dict[str, str], source: Record) -> list[str]:
    result = ["open DualLockout"]
    for variant, label in labels.items():
        name = f"{PREFIX}_{variant}"
        spec = trial_state(variant == "twin")
        raw = source[variant]["raw_pitch_and_contact_bounds"]
        for key, value in spec.items():
            low, high = raw[key]
            if not low <= value <= high:
                raise ValueError(
                    f"Direct RGB reading for {key} excludes the physical fixture."
                )
        physical = ", ".join(integer(spec[key]) for key in STATE_FIELDS)
        exact = geometry["worlds"][variant]["witness"]
        if exact != fields(spec):
            raise ValueError("The authored position and exact event state disagree.")
        result.append(f"def {name}_machine : Machine := ⟨{physical}⟩")
        result.append(f"def {name}_world : State := events {name}_machine")
        fit = []
        propositions = []
        for key in FIELDS:
            a, b = source[variant]["bounds"][key]
            if not a <= exact[key] <= b or a <= 0 < b:
                raise ValueError(
                    f"RGB margin for {key} lacks a decisive exact witness."
                )
            fit.extend(
                (f"({integer(a)} ≤ state.{key})", f"(state.{key} ≤ {integer(b)})")
            )
            propositions.append(
                f"(0 < state.{key})" if a > 0 else f"(¬ 0 < state.{key})"
            )
        admits = f"{name}_admits"
        result.append(f"def {admits} (state : State) : Prop := " + " ∧ ".join(fit))
        result.append(
            theorem(
                f"{name}_consistent",
                f"{admits} {name}_world",
                f"by unfold {admits}; decide",
            )
        )
        # Keep per-option proof goals small: resolve signs independently before
        # simplifying the exact finite count for that option.
        for letter in OPTIONS:
            sign = "" if letter in label else "¬ "
            claim = f"{sign}passes state .{letter.lower()}"
            lines = [
                f"have h{i} : {propositions[FIELDS.index(f'g{letter}{i}')]} := by omega"
                for i in range(EVENTS)
            ]
            unfold = ", ".join(
                [
                    "passes",
                    "candidateMargins",
                    "clearCount",
                    *(f"h{i}" for i in range(EVENTS)),
                ]
            )
            tactic = (
                f"by\n  intro state evidence\n  unfold {admits} at evidence\n  "
                + "\n  ".join(lines)
            )
            tactic += f"\n  simp [{unfold}]"
            result.append(
                theorem(
                    option_name(name, letter),
                    f"∀ state, {admits} state → {claim}",
                    tactic,
                )
            )
        statement = " ∧ ".join(
            f"({'¬ ' if k not in label else ''}passes state .{k.lower()})"
            for k in OPTIONS
        )
        checked = ", ".join(f"{option_name(name, k)} state h" for k in OPTIONS)
        result.append(
            theorem(
                f"{name}_source",
                f"∀ state, {admits} state → {statement}",
                f"by\n  intro state h\n  exact ⟨{checked}⟩",
            )
        )
        result.append(
            theorem(f"{name}_gt", statement.replace(" state ", f" {name}_world "))
        )
    return result


RECIPE = Recipe(
    query=QUERY,
    prefix=PREFIX,
    source=read,
    proofs=proofs,
    check_geometry=check_geometry,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
