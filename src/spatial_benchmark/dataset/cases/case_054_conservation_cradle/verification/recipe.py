"""Generate the standard proof from neutral RGBs and the audited native worlds."""

from json import dumps, loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import (
    VARIANTS,
    image_path,
    original_images,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_054_conservation_cradle.geometry import audit
from spatial_benchmark.dataset.cases.case_054_conservation_cradle.layout import (
    CASE_ID,
    QUERY,
    geometry,
)
from .measure import photo_measure
from .physical import physical_tangencies, small_move, source_numbers

LETTERS = "ABCD"
STATES = {"base": "base", "twin": "04"}


def proof(name: str, head: str, body: str) -> str:
    return f"theorem {name} {head} := by\n{body}\n#print axioms {name}\n"


def value(row: int | list) -> str:
    if isinstance(row, int):
        return f"({row})" if row < 0 else str(row)
    return "⟨" + ", ".join(value(x) for x in row) + "⟩"


def check_geometry(layout: Record, receipt: Record) -> list[str]:
    if (
        layout != geometry()
        or receipt["authored_layout"] != layout
        or receipt["stage"] != "dressed"
    ):
        raise ValueError("The selected camera pool does not match the reviewed cradle.")
    captures = receipt["captures"]
    keys = {(e["state"], e["role"]) for e in captures}
    if len(captures) != 20 or keys != {
        (state, role) for state in layout["worlds"] for role in range(1, 5)
    }:
        raise ValueError("The complete same-camera controls are missing.")
    for row in captures:
        outward = ({"west"}, {"south"}, {"A", "B"}, {"C", "D"})[row["role"] - 1]
        if not row["cpu_cycles"] or row["size_px"] != [1600, 1266]:
            raise ValueError("Expected native CPU frames at the locked dimensions.")
        hidden = {"west", "south", *LETTERS} - outward
        if set(row["excluded_by_image_halfspace"]) != hidden:
            raise ValueError(
                "A hidden roller group lacks its certified frustum separation."
            )
    for world in layout["worlds"].values():
        physical_tangencies(world)
    return [
        "The slab and template rollers have actual mesh tangency along one straight side with positive vertical overlap.",
        "The full roller sleeve has no stone penetration; its mounting hardware remains outside the contact plane.",
        "The cropped roller groups are beyond a verified single image half-space. Each retained crop keeps the same signed chart and complete intended restraints.",
        "The four-round-contact test has no applied loading, rolling-body law, or predetermined path. The roller head centers stay fixed throughout the test.",
    ]


def labels(world: Record) -> dict[str, str]:
    return {
        k: audit(world["authored_layout"]["worlds"][v])["answer"]
        for k, v in STATES.items()
    }


def bands_of(images: Record) -> Record:
    coordinates = {
        letter: [
            images[role]["views"][letter]["contacts"][side]["offset_band_mm"]
            for side in ("right", "top")
        ]
        for role, group in (("03", "AB"), ("04", "CD"))
        for letter in group
    }
    return {
        "west": images["01"]["views"]["old"]["contacts"]["cap"]["offset_band_mm"],
        "south": images["02"]["views"]["old"]["contacts"]["cap"]["offset_band_mm"],
        "options": coordinates,
    }


def cases_of(bands: Record) -> Record:
    a, c = bands["west"], bands["south"]
    guards = {}
    for label, (b, d) in bands["options"].items():
        side = (b[0] - a[1], b[1] - a[0])
        ends = (c[0] - d[1], c[1] - d[0])
        if side[0] > 0 and ends[1] < 0:
            kind = "jamRising"
        elif side[1] < 0 and ends[0] > 0:
            kind = "jamFalling"
        elif side[1] < 0 and ends[1] < 0:
            kind = "freeFalling"
        elif side[0] > 0 and ends[0] > 0:
            kind = "freeRising"
        else:
            raise ValueError(
                f"Photographed uncertainty crosses a sign boundary for {label}."
            )
        guards[label] = {
            "east_minus_west_mm": list(side),
            "south_minus_north_mm": list(ends),
            "certificate": kind,
            "locked": kind.startswith("jam"),
        }
    return guards


def source(root: Path, layout: Record, world: Record) -> Record:
    originals = original_images(root)
    links = loads((root / "private/native-to-neutral.json").read_text())
    marks = loads((Path(__file__).resolve().parent / "crop-marks.json").read_text())
    lookup = {(r["state"], r["role"]): r["sha256"] for r in world["captures"]}
    observed = {}
    for variant in VARIANTS:
        state = STATES[variant]
        records = {}
        if [x["view"] for x in originals[variant]] != [1, 2, 3, 4]:
            raise ValueError("The four reviewed source roles must remain in order.")
        for row in originals[variant]:
            role = row["view"]
            key = f"{role:02d}"
            entry = links[variant][key]
            if (
                row["sha256"] != entry["neutral_png_sha256"]
                or entry["native_png_sha256"] != lookup[(state, role)]
            ):
                raise ValueError("A selected RGB lost its native capture provenance.")
            read = photo_measure(
                image_path(root, row["path"]), marks[f"{state}:{key}"], role
            )
            if read["sha256"] != row["sha256"]:
                raise ValueError("A source mark was made on different original bytes.")
            records[key] = read
        bands = bands_of(records)
        verdicts = cases_of(bands)
        if (
            "".join(k for k, v in verdicts.items() if v["locked"])
            != labels(world)[variant]
        ):
            raise ValueError(
                "The guarded native image read and the physical proof disagree."
            )
        observed[variant] = {
            "measured_rgb": records,
            "bands": bands,
            "verdicts": verdicts,
        }
    model = layout["worlds"]
    return loads(
        dumps(
            {
                "observations": observed,
                "raw_capture_links": links,
                "physical_tangencies": {
                    key: physical_tangencies(w) for key, w in model.items()
                },
                "finite_move_a": small_move(model["base"], "A"),
                "reader_assumptions": [
                    "Match each template to the stone with its clipped corner, single square, horizontal two-stud bar and ruled center axes.",
                    "Visible ruler-frame dots and round roller axle centers are coplanar to the guarded chart tolerance.",
                    "Round sleeves are tangent, passive and frictionless. The relevant contacts are normal to the rigid planar sides.",
                ],
            }
        )
    )


def alts(rows: Record) -> str:
    return "\n".join(f"    | {i} => {value(rows[k])}" for i, k in enumerate(LETTERS))


def world_def(name: str, w: Record) -> str:
    data = source_numbers(w)
    return f"""def {name} : World where
  scale := {data["scale"]}
  west := {value(data["west"])}
  south := {value(data["south"])}
  plate := {value(data["plate"])}
  alternative i := match i with
{alts(data["options"])}
"""


def source_def(name: str, data: Record) -> str:
    return f"""def {name} : Source where
  west := {value(data["west"])}
  south := {value(data["south"])}
  alternative i := match i with
{alts(data["options"])}
"""


def world_name(key: str) -> str:
    return "nominal" if key == "base" else f"control{key}"


def predicate(w: str, option: int, locked: bool) -> str:
    test = f"Locked ({w}.offsets {option})"
    return test if locked else f"¬ ({test})"


def option_proofs(
    options: dict[str, str], answers: dict[str, str], evidence: Record
) -> list[str]:
    commands = []
    for variant in VARIANTS:
        rows = evidence["observations"][variant]["verdicts"]
        for letter in options:
            i = LETTERS.index(letter)
            guard = rows[letter]["certificate"]
            option = option_name(f"{CASE_ID}_{variant}", letter)
            body = f"{guard} seen {i} (by decide) (by decide)"
            if not rows[letter]["locked"]:
                body = f"freeOfSameSense ({body})"
            commands.append(
                proof(
                    option,
                    f"(w : World) (seen : w.fits {variant}Bands) : {predicate('w', i, letter in answers[variant])}",
                    f"  exact {body}",
                )
            )
    return commands


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    worlds = layout["worlds"]
    rows = ["open Cradle"]
    rows.extend(world_def(world_name(key), w) for key, w in worlds.items())
    for key, w in worlds.items():
        name = world_name(key)
        result = audit(w)["answer"]
        if key != "base":
            rows.append(
                proof(
                    f"{name}_retains",
                    f": Retains {int(key)} nominal {name}",
                    "  decide",
                )
            )
        for i, letter in enumerate(LETTERS):
            check = f"{name}_{letter.lower()}"
            rows.append(
                proof(
                    f"{check}_tangent",
                    f": TangentWithoutOverlap {name}.plate ({name}.offsets {i})",
                    "  decide",
                )
            )
            locked = letter in result
            method = "lockedOfOpposite" if locked else "freeOfSameSense"
            rows.append(
                proof(
                    f"{check}_exact",
                    f": {predicate(name, i, locked)}",
                    f"  exact {method} (by decide)",
                )
            )
            if not locked:
                data = source_numbers(w)
                a, c = data["west"], data["south"]
                b, d = data["options"][letter]
                theta = 2 if b > a else -2
                motion = [(a + b) * theta // 2, -(c + d) * theta // 2, theta]
                rows.append(
                    proof(
                        f"{check}_opening_screw",
                        f": StrictMotion ({name}.offsets {i}) {value(motion)}",
                        "  decide",
                    )
                )
    fin = small_move(worlds["base"], "A")["lean_finite_parameters"]
    params = " ".join(value(x) for x in fin)
    rows.append(
        proof(
            "nominal_a_finite_clearance",
            f": FiniteClearance nominal.plate (nominal.offsets 0) {params}",
            "  decide",
        )
    )
    for variant, state in STATES.items():
        name = world_name(state)
        data = evidence["observations"][variant]
        rows.append(source_def(f"{variant}Bands", data["bands"]))
        rows.append(
            proof(
                f"{CASE_ID}_{variant}_nonvacuous",
                f": {name}.fits {variant}Bands",
                "  decide",
            )
        )
        exact = ", ".join(f"{name}_{k.lower()}_exact" for k in LETTERS)
        outcome = " ∧ ".join(
            predicate(name, i, k in answers[variant]) for i, k in enumerate(LETTERS)
        )
        rows.append(
            proof(f"{CASE_ID}_{variant}_gt", f": {outcome}", f"  exact ⟨{exact}⟩")
        )
    rows.extend(option_proofs({k: k for k in LETTERS}, answers, evidence))
    for variant, answer in answers.items():
        outcome = " ∧ ".join(
            predicate("w", i, k in answer) for i, k in enumerate(LETTERS)
        )
        support = ", ".join(
            f"{CASE_ID}_{variant}_option_{k.lower()} w read" for k in LETTERS
        )
        rows.append(
            proof(
                f"{CASE_ID}_{variant}_source",
                f"(w : World) (read : w.fits {variant}Bands) : {outcome}",
                f"  exact ⟨{support}⟩",
            )
        )
    return rows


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
