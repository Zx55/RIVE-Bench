"""Compile native whole-box phase comparisons and exact control completions."""

from json import loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import (
    VARIANTS,
    image_path,
    original_images,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_063_beacon_phase_exhibit.geometry import (
    evaluate,
)
from spatial_benchmark.dataset.cases.case_063_beacon_phase_exhibit.layout import (
    CASE_ID,
    QUERY,
    geometry,
)
from .measure import measure

STATES = {"base": "base", "twin": "04"}
LETTERS = "ABCD"


def theorem(name: str, header: str, body: str) -> str:
    return f"theorem {name} {header} := by\n{body}\n#print axioms {name}\n"


def value(row: int | list) -> str:
    if isinstance(row, int):
        return f"({row})" if row < 0 else str(row)
    return "⟨" + ", ".join(value(v) for v in row) + "⟩"


def labels(stage: Record) -> dict[str, str]:
    return {
        k: evaluate(stage["authored_layout"]["worlds"][state])["answer"]
        for k, state in STATES.items()
    }


def check_geometry(config: Record, stage: Record) -> list[str]:
    if (
        config != geometry()
        or config != stage["authored_layout"]
        or stage["stage"] != "dressed"
    ):
        raise ValueError("Archived geometry and final photos disagree.")
    rows = stage["captures"]
    if len(rows) != 25 or {(r["state"], r["role"]) for r in rows} != {
        (k, i) for k in config["worlds"] for i in range(1, 6)
    }:
        raise ValueError("The viewed pool must have all twenty-five RGBs.")
    if not all(row["cpu_cycles"] and row["size_px"] == [1560, 1235] for row in rows):
        raise ValueError("Unexpected renderer or RGB format.")
    for w in config["worlds"].values():
        rate = w["drive"]["red_direction"]
        sweep = w["drive"]["sweep_deg"]
        jog = w["drive"]["test_jog_deg"]
        if rate not in {-1, 1} or not 0 < jog < sweep < 180:
            raise ValueError("Unphysical sign, finite stop or test-jog convention.")
        for d in w["dials"].values():
            if (
                d["cream_rate"] not in {1, -2}
                or (d["red_deg"] - d["cream_deg"]) % 360 == 0
            ):
                raise ValueError("Unreviewed pulley family or zero initial separation.")
        evaluate(w)
    return [
        "All four dial pairs have one center and forward-most pointer strokes on parallel planes. Sight-line rectification uses the four photographed cardinal screw centers, and direction is measured from two locations on the same pointer shaft.",
        "A/B show visibly open equal-radius drives. C/D use crossed straps and a doubled input radius. The crank-facing ratio plates corroborate the measured scale and visible continuity.",
        "The covered red transmission has equal non-slip pulleys. Its red stripe and observed clockwise-input witness show the sign of one short jig, with the optical view from the same side as the pointer pair photographs.",
        "The permanent wind repeater is mechanically separate and its opposite mark cannot replace the tested red transmission.",
    ]


def bounds(photos: Record) -> Record:
    rates = {}
    gaps = {}
    for role in ("2", "3"):
        for k, dial in photos[role]["dials"].items():
            rates[k] = dial["drive_rate"]
            gaps[k] = dial["red_ahead_mdeg"]
    return {
        "sweep": photos["1"]["sweep_mdeg"],
        "redRate": photos["4"]["red_rate"],
        "pairs": {k: [rates[k], gaps[k]] for k in LETTERS},
    }


def judgments(bands: Record) -> Record:
    out = {}
    for k, (ivory, lead) in bands["pairs"].items():
        close = ivory - bands["redRate"]
        speed = abs(close)
        gap = lead if close >= 0 else [360000 - lead[1], 360000 - lead[0]]
        covered = [speed * q for q in bands["sweep"]]
        if not 0 < gap[0] <= gap[1] < 360000:
            raise ValueError(f"The source gap for {k} crosses a full-turn edge.")
        if speed == 0:
            yes = False
            proof = "constant_nonzero"
            margin = gap[0]
        elif gap[1] < covered[0]:
            yes = True
            proof = "strict_interior_hit"
            margin = min(gap[0], covered[0] - gap[1])
        elif covered[1] < gap[0]:
            yes = False
            proof = "strictly_after_stop"
            margin = gap[0] - covered[1]
        else:
            raise ValueError(
                f"The fitted finite-stroke bands overlap for {k}: {gap, covered}"
            )
        out[k] = {
            "aligns": yes,
            "speed": speed,
            "directed_gap_mdeg": gap,
            "coverage_mdeg": covered,
            "guard_mdeg": margin,
            "reason": proof,
        }
    return out


def source(root: Path, _config: Record, stage: Record) -> Record:
    origins = original_images(root)
    raw = {(p["state"], p["role"]): p for p in stage["captures"]}
    links = loads((root / "private/native-to-neutral.json").read_text())
    marks = loads(Path(__file__).with_name("crop-marks.json").read_text())
    content = {}
    for name in VARIANTS:
        state = STATES[name]
        pictures = {}
        reading_768 = {}
        if [r["view"] for r in origins[name]] != [1, 2, 3, 4]:
            raise ValueError("The four sufficient originals must stay in order.")
        for sample in origins[name]:
            number = sample["view"]
            key = f"{number:02d}"
            link = links[name][key]
            if (
                link["native_png_sha256"] != raw[state, number]["sha256"]
                or link["neutral_png_sha256"] != sample["sha256"]
            ):
                raise ValueError("The named source no longer binds the native capture.")
            path = image_path(root, sample["path"])
            pack = marks[f"{state}:{number}"]
            item = measure(path, pack, number)
            if (
                item["sha256"] != sample["sha256"]
                or item["decoded_reading_sha256"] != link["decoded_rgb_sha256"]
            ):
                raise ValueError("A measured RGB differs from the bound source.")
            pictures[str(number)] = item
            reading_768[str(number)] = measure(path, pack, number, 768)
        guarded = bounds(pictures)
        smaller = bounds(reading_768)
        full_judging = judgments(guarded)
        small_judging = judgments(smaller)
        expected = labels(stage)[name]
        for verdict in (full_judging, small_judging):
            if "".join(k for k, q in verdict.items() if q["aligns"]) != expected:
                raise ValueError("Measured option diverges from authored geometry.")
        content[name] = {
            "sources": pictures,
            "bands": guarded,
            "verdicts": full_judging,
            "resized_768": {
                "sources": reading_768,
                "bands": smaller,
                "verdicts": small_judging,
            },
        }
    return {
        "readings": content,
        "raw_to_neutral": links,
        "assumptions": [
            "The pulley ratios are exact mechanical values confirmed by the physical 1:1 / 2:1 inscriptions and the decoded rim bands. Comparing open versus crossed candidate traces decodes both signed ivory rates.",
            "No-slip operation and a one-to-one red drive are stated; the role-4 pulse delta distinguishes the hidden motion sign.",
            "Physical cardinal marker positions define each front plane. Two aligned RGB cross-sections on a pointer shaft give its line independently of the small plane offset to the backing plate.",
            "The pointer and stop pixel-center errors are jointly outward-enclosed. Opposite-side stops and a constant nonzero phase separation exclude angular wrap ambiguity at the start.",
            "Locator seeds only propose search neighborhoods for observable color or dark screw centers. Physical rim and belt measurements compare both alternatives from RGB.",
        ],
    }


def encode(name: str, row: Record, measured: bool) -> str:
    ty = "Source" if measured else "Exhibit"
    scale = "" if measured else "\n  scale := 1"
    pairs = "\n".join(
        f"    | {i} => {value(row['pairs'][k])}" for i, k in enumerate(LETTERS)
    )
    return f"""def {name} : {ty} where{scale}
  sweep := {value(row["sweep"])}
  redRate := {value(row["redRate"])}
  pairs i := match i with
{pairs}
"""


def exact(w: Record) -> Record:
    return {
        "sweep": 1000 * w["drive"]["sweep_deg"],
        "redRate": w["drive"]["red_direction"],
        "pairs": {
            k: [v["cream_rate"], 1000 * ((v["red_deg"] - v["cream_deg"]) % 360)]
            for k, v in w["dials"].items()
        },
    }


def predicate(w: str, i: int, yes: bool) -> str:
    p = f"Aligns {w} {i}"
    return p if yes else f"¬ ({p})"


def clues(yes: bool, speed: int) -> str:
    if yes:
        return "  exact reachesBefore (by decide) (by decide) (by decide)"
    if speed == 0:
        return "  exact neverAtZeroRate (by decide)"
    return "  exact reachesTooLate (by decide) (by decide)"


def measured_clues(i: int, yes: bool, speed: int) -> str:
    if yes:
        return f"  exact measuredHit h {i} (by decide) (by decide) (by decide)"
    if speed == 0:
        return f"  exact measuredStaticMiss h {i} (by decide) (by decide)"
    return f"  exact measuredMiss h {i} (by decide) (by decide)"


def proofs(config: Record, answers: dict[str, str], source: Record) -> list[str]:
    commands = ["open Beacon"]
    for state, w in config["worlds"].items():
        key = "nominal" if state == "base" else f"change{state}"
        commands.append(encode(key, exact(w), False))
        if state != "base":
            commands.append(
                theorem(
                    f"{key}_retains_other_roles",
                    f": Retains {int(state)} nominal {key}",
                    "  decide",
                )
            )
        options = evaluate(w)["options"]
        for i, k in enumerate(LETTERS):
            out = options[k]
            yes = out["aligns"]
            commands.append(
                theorem(
                    f"{key}_{k.lower()}_option",
                    f": {predicate(key, i, yes)}",
                    clues(yes, abs(out["signed_closing_rate_deg_per_crank_degree"])),
                )
            )
    for name, state in STATES.items():
        key = "nominal" if state == "base" else f"change{state}"
        for token, fit in (
            (name, source["readings"][name]),
            (f"{name}Small", source["readings"][name]["resized_768"]),
        ):
            ident = f"{token}Bands"
            commands.append(encode(ident, fit["bands"], True))
            commands.append(
                theorem(
                    f"{CASE_ID}_{token}_nonvacuous", f": {key}.fits {ident}", "  decide"
                )
            )
            for i, k in enumerate(LETTERS):
                verdict = fit["verdicts"][k]
                yes = verdict["aligns"]
                option = f"{CASE_ID}_{token}"
                commands.append(
                    theorem(
                        option_name(option, k),
                        f"(w : Exhibit) (h : w.fits {ident}) : {predicate('w', i, yes)}",
                        measured_clues(i, yes, verdict["speed"]),
                    )
                )
            conditions = " ∧ ".join(
                predicate("w", i, k in answers[name]) for i, k in enumerate(LETTERS)
            )
            cases = ", ".join(
                f"{option_name(f'{CASE_ID}_{token}', k)} w h" for k in LETTERS
            )
            commands.append(
                theorem(
                    f"{CASE_ID}_{token}_source",
                    f"(w : Exhibit) (h : w.fits {ident}) : {conditions}",
                    f"  exact ⟨{cases}⟩",
                )
            )
        conditions = " ∧ ".join(
            predicate(key, i, k in answers[name]) for i, k in enumerate(LETTERS)
        )
        cases = ", ".join(f"{key}_{k.lower()}_option" for k in LETTERS)
        commands.append(
            theorem(f"{CASE_ID}_{name}_gt", f": {conditions}", f"  exact ⟨{cases}⟩")
        )
    return commands


RECIPE = Recipe(
    query=QUERY,
    prefix=CASE_ID,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    labels=labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
