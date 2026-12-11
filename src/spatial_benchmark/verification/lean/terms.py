"""Serialize exact coordinates and theorem templates for Lean."""

from fractions import Fraction
from typing import Any


MILLIMETRES = 1_000


def millimetres(value: int | float) -> int:
    scaled = Fraction(str(value)) * MILLIMETRES
    if scaled.denominator != 1:
        raise ValueError(f"{value} m is not exact at the millimetre boundary.")
    return scaled.numerator


def integer(value: int) -> str:
    if type(value) is not int:
        raise ValueError(f"Expected an integer, received {value!r}.")
    return str(value)


def triple(
    values: list[int | float] | tuple[int | float, ...],
    scale: Fraction = Fraction(MILLIMETRES),
) -> str:
    widths = [Fraction(str(value)) * scale for value in values]
    if any(width.denominator != 1 for width in widths):
        raise ValueError(f"Dimensions {values} are inexact at scale {scale}.")
    a, b, c = (width.numerator for width in widths)
    return f"⟨{a}, {b}, {c}⟩"


def interval(bounds: list[int] | tuple[int, int]) -> str:
    low, high = bounds
    if low > high:
        raise ValueError("A proof interval must be ordered.")
    return f"⟨{integer(low)}, {integer(high)}⟩"


def theorem(name: str, statement: str, tactic: str = "by decide") -> str:
    return f"theorem {name} : {statement} := {tactic}\n#print axioms {name}\n"


def affirmative(label: str, proposition: str) -> str:
    return proposition if label == "A" else f"¬ ({proposition})"


def boxed(point: list[list[int]], scale: int = 1) -> str:
    x, y, z = (igrange(span, scale) for span in point)
    return f"⟨{x}, {y}, {z}⟩"


def point(coords: list[int], scale: int = 1) -> str:
    return "⟨" + ", ".join(str(n * scale) for n in coords) + "⟩"


def igrange(span: list[int], scale: int = 1) -> str:
    return interval(tuple(end * scale for end in span))


def window_term(bounds: dict[str, Any]) -> str:
    return "⟨" + ", ".join(igrange(bounds[axis]) for axis in ("depth", "x", "z")) + "⟩"


def obstacle_list(obstacles: dict[str, Any], scale: int) -> str:
    return "[" + ", ".join(boxed(box, scale) for box in obstacles.values()) + "]"
