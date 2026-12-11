"""Standard benchmark Recipe for source-only stage sightbank verification."""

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

from spatial_benchmark.dataset.cases.case_052_stage_sightbank.geometry import evaluate
from spatial_benchmark.dataset.cases.case_052_stage_sightbank.layout import (
    CASE_ID,
    QUERY,
    geometry,
)
from .certify import LETTERS, claim, render_instance
from .measure import photo_measure

STATES = {"base": "base", "twin": "04"}
NAMES = {"base": "BaseReadout", "twin": "TwinReadout"}
RAW_ROLE_IDS = list(range(1, 6))


def check_geometry(layout: Record, world: Record) -> list[str]:
    if layout != geometry() or world["authored_layout"] != layout:
        raise ValueError("Renderer and frozen sightbank geometry disagree.")
    if world["stage"] != "dressed" or len(world["captures"]) != 30:
        raise ValueError("The full dressed camera and control pool is required.")
    captured = {(row["state"], row["role"]) for row in world["captures"]}
    expected = {(key, role) for key in layout["worlds"] for role in RAW_ROLE_IDS}
    if captured != expected:
        raise ValueError("The five images of each exact room layout were not captured.")
    if not all(
        row["cpu_cycles"] and row["size_px"] == [1600, 1266]
        for row in world["captures"]
    ):
        raise ValueError(
            "A source/control lacks its native CPU Cycles capture receipt."
        )
    return [
        "The orthogonal stripe lines are physically straight and parallel within each pair.",
        "The eye mark varies only with its measured brass-notch height and the two stripe planes.",
        "Letter-matched shafts lie on distinct positive-depth rows and use the common square-tile frame.",
        "Both source packets are native captures of the same cameras. In the twin only the far B rod and its mounts are raised.",
        "The symmetric pad and vertically banded mounts provide independent foot and height witnesses. Kernel checks use scene geometry consistent with the photographed guards.",
    ]


def labels(world: Record) -> dict[str, str]:
    return {
        variant: "".join(evaluate(world["authored_layout"]["worlds"][key])["answer"])
        for variant, key in STATES.items()
    }


def source(root: Path, layout: Record, world: Record) -> Record:
    placements = loads(
        (Path(__file__).resolve().parent / "crop-marks.json").read_text()
    )
    originals = original_images(root)
    native = loads((root / "private/native-to-neutral.json").read_text())
    native_captures = {
        (row["state"], row["role"]): row["sha256"] for row in world["captures"]
    }
    readings = {}
    for variant in VARIANTS:
        photos = {}
        nodes = originals[variant]
        if [reading["view"] for reading in nodes] != RAW_ROLE_IDS:
            raise ValueError(
                "Sightbank requires the five reviewed roles in fixed order."
            )
        for node in nodes:
            role = node["view"]
            key = f"{role:02d}"
            mark_set = f"alt-{key}" if variant == "twin" and role == 4 else key
            file = image_path(root, node["path"])
            row = native[variant][key]
            if row["native_png_sha256"] != native_captures[(STATES[variant], role)]:
                raise ValueError("Neutral original is missing its renderer hash link.")
            if row["neutral_png_sha256"] != node["sha256"]:
                raise ValueError("Neutral source digest differs from its capture link.")
            measured = photo_measure(file, placements[mark_set], role)
            measured["file"] = node["path"]
            if measured["sha256"] != node["sha256"]:
                raise ValueError("Decoded RGB measurement does not bind the original.")
            photos[key] = measured

        _, verification = render_instance(
            photos,
            layout["worlds"],
            STATES[variant],
            labels(world)[variant],
            include_omissions=variant == "base",
        )
        readings[variant] = {"observed_rgb": photos, "formal_bands": verification}
    return loads(
        dumps(
            {
                "observations": readings,
                "renderer_links": native,
                "reader_assumptions": [
                    "Each named case view uses full-frame pinhole projection with square pixels. The independent band/reprojection checks establish the vertical transfer in the fitted floor chart.",
                    "The signed X seam and increasing floor row stamps establish registration; the captured pose is not used as input to measurement.",
                    "The upright bands and broad stand ticks are separated by one square tile width as given in the question.",
                    "Optical silhouette centerlines, symmetric base pads, and identical physical end brackets tie the RGB samples to the geometric rod axes.",
                    "Visible same-photo pad and cap repetitions bound small occluded mounting dimensions.",
                ],
            }
        )
    )


def option_expression(world: str, letter: str, is_correct: bool) -> str:
    index = LETTERS.index(letter)
    option = f"({world}.pairs {index}).crosses {world}.eye"
    return option if is_correct else f"¬ ({option})"


def proofs(layout: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    commands = ["open Sightbank"]
    for variant in VARIANTS:
        name = NAMES[variant]
        room = "nominal" if variant == "base" else "other04"
        answer = answers[variant]
        raw, verification = render_instance(
            evidence["observations"][variant]["observed_rgb"],
            layout["worlds"],
            STATES[variant],
            answer,
            include_omissions=variant == "base",
        )
        if verification != evidence["observations"][variant]["formal_bands"]:
            # The JSON snapshot converts the closed rational bands to lists.
            import json

            if (
                json.loads(json.dumps(verification))
                != evidence["observations"][variant]["formal_bands"]
            ):
                raise ValueError(
                    "The archived source box changed between preparation and Lean emission."
                )
        body = raw.split("open Sightbank\n\n", 1)[1]
        commands.append(f"namespace {name}\n\n{body}\nend {name}")
        prefix = f"{CASE_ID}_{variant}"
        suffix = " ∧ ".join(
            option_expression(f"{name}.{room}", letter, letter in answer)
            for letter in LETTERS
        )
        commands.append(claim(f"{prefix}_gt", f": {suffix}", "  decide"))
        universal = " ∧ ".join(
            option_expression("w", letter, letter in answer) for letter in LETTERS
        )
        conjuncts = ", ".join(
            f"{name}.{CASE_ID}_option_{letter.lower()} w h" for letter in LETTERS
        )
        commands.append(
            claim(
                f"{prefix}_source",
                f"(w : World) (h : w.fits {name}.seen) : {universal}",
                f"  exact ⟨{conjuncts}⟩",
            )
        )
    return commands


def option_proofs(
    options: dict[str, str], answers: dict[str, str], _evidence: Record
) -> list[str]:
    output = []
    for variant in VARIANTS:
        name = NAMES[variant]
        for letter in options:
            head = f"(w : World) (h : w.fits {name}.seen) : " + option_expression(
                "w", letter, letter in answers[variant]
            )
            output.append(
                claim(
                    option_name(f"{CASE_ID}_{variant}", letter),
                    head,
                    f"  exact {name}.{CASE_ID}_option_{letter.lower()} w h",
                )
            )
    return output


RECIPE = Recipe(
    query=QUERY,
    prefix=CASE_ID,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    labels=labels,
    option_proofs=option_proofs,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
