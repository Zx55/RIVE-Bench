"""Evaluate the unilateral four-roller constraints of a planar cradle."""

from copy import deepcopy
from itertools import product
from json import dumps, loads
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent
Record = dict[str, Any]
ROLES = ("01", "02", "03", "04")


def layout() -> Record:
    return loads((ROOT / "layout.json").read_text())


def alternate(world: Record, role: str) -> Record:
    variant = deepcopy(world)
    delta = variant["controls"][role]
    if "old_west" in delta:
        variant["old"]["west_y"] = delta["old_west"]
    elif "old_south" in delta:
        variant["old"]["south_x"] = delta["old_south"]
    else:
        variant["choices"][delta["choice"]] = delta["new_row"]
    return variant


def verdict(a: float, c: float, b: float, d: float) -> Record:
    side, ends = b - a, c - d
    assert side != 0 and ends != 0
    jammed = side * ends < 0
    witness = None
    if not jammed:
        omega = 1 if side > 0 else -1
        u = omega * (a + b) / 2
        v = -omega * (c + d) / 2
        gaps = [u - omega * a, -u + omega * b, v + omega * c, -v - omega * d]
        assert min(gaps) > 0
        witness = {"twist": [u, v, omega], "strict_pad_separation_rates": gaps}
    pure_rotation = any(
        min(-omega * a, omega * b, omega * c, -omega * d) >= 0 for omega in (-1, 1)
    )
    return {
        "right_minus_left_y": side,
        "bottom_minus_top_x": ends,
        "jammed": jammed,
        "witness": witness,
        "pure_rotation_possible": pure_rotation,
    }


def audit(world: Record) -> Record:
    a, c = world["old"]["west_y"], world["old"]["south_x"]
    half_x, half_y = world["plate_half_extents_m"]
    chamfer = world["plate_corner_chamfer_m"]
    assert -half_y < a < half_y - chamfer and -half_x < c < half_x
    trials = {}
    for letter, (b, d) in world["choices"].items():
        assert -half_y < b < half_y and -half_x + chamfer < d < half_x
        options = [(v - 0.027, v + 0.027) for v in (a, c, b, d)]
        checks = [verdict(*values) for values in product(*options)]
        exact = verdict(a, c, b, d)
        assert all(q["jammed"] == exact["jammed"] for q in checks)
        x = [r["right_minus_left_y"] for r in checks]
        y = [r["bottom_minus_top_x"] for r in checks]
        trials[letter] = exact | {"bands": [[min(x), max(x)], [min(y), max(y)]]}
    return {
        "rows": trials,
        "answer": "".join(letter for letter, row in trials.items() if row["jammed"]),
        "pure_motion_shortcut": "".join(
            letter
            for letter, row in trials.items()
            if not row["pure_rotation_possible"]
        ),
    }


def receipt(world: Record) -> Record:
    base = audit(world)
    rivals = {role: audit(alternate(world, role)) for role in ROLES}
    assert base["answer"] == "BCD"
    assert base["pure_motion_shortcut"] == "ABCD"
    assert [row["answer"] for row in rivals.values()] == ["C", "ABC", "ABCD", "BD"]
    return {"nominal": base, "omission_variants": rivals}


if __name__ == "__main__":
    (ROOT / "metric-audit.json").write_text(dumps(receipt(layout()), indent=2) + "\n")
