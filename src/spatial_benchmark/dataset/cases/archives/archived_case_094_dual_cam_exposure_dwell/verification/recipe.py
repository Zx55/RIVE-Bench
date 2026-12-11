"""Extract calibrated distances and the two cam assignments from the original RGB."""

from dataclasses import replace
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.authoring.room_survey import create_room_recipe
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import Point2
from spatial_benchmark.dataset.cases.archives.archived_case_094_dual_cam_exposure_dwell.layout import (
    BENCH_LOCATORS,
    CASE_ID,
    CONTROLS,
    FITTED_LOCATORS,
    PEG_COLOR,
    PEG_OFFSETS,
    QUERY,
)
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.lean.terms import theorem


def cassette_pattern(
    image: Image.Image, plate: Record, locator: Point2
) -> tuple[bool, ...]:
    """Find both arms of the fork or the central peg on the square locator."""
    width, height = image.size
    pitch = width / max(plate["width"] + 0.7, (plate["height"] + 0.7) * width / height)
    radius = round(0.14 * pitch)
    pattern = []
    for dx, dy in PEG_OFFSETS:
        x = round(width / 2 + (locator[0] + dx) * pitch)
        y = round(height / 2 - (locator[1] + dy) * pitch)
        patch = image.crop((x - radius, y - radius, x + radius + 1, y + radius + 1))
        matching = sum(
            max(
                abs(channel - expected)
                for channel, expected in zip(pixel, PEG_COLOR, strict=True)
            )
            <= 4
            for pixel in patch.getdata()
        )
        pattern.append(matching >= 12)
    return tuple(pattern)


def read_fit(
    plates: list[Record], visual: Record, paths: dict[str, Path]
) -> dict[str, int]:
    bench_sha, fitted_sha = (visual[str(view)]["sha256"] for view in (1, 6))
    with Image.open(paths[bench_sha]) as original:
        bench = original.convert("RGB")
    with Image.open(paths[fitted_sha]) as original:
        fitted = original.convert("RGB")

    left, right = (cassette_pattern(bench, plates[0], at) for at in BENCH_LOCATORS)
    first, second = (cassette_pattern(fitted, plates[5], at) for at in FITTED_LOCATORS)
    if (left, right) != ((True, False, True), (False, True, False)):
        raise ValueError(
            "The bench image must show the left fork and right square locators."
        )
    if (first, second) not in ((left, right), (right, left)):
        raise ValueError(
            "The installed shafts must show exactly one of each bench locator."
        )
    return {"square_first": int(first == right)}


def source(root: Path, geometry: Record, world: Record) -> Record:
    paths = {
        row["sha256"]: root / row["path"]
        for items in original_images(root).values()
        for row in items
    }

    def categorical(plates: list[Record], visual: Record) -> dict[str, int]:
        return read_fit(plates, visual, paths)

    return create_room_recipe(
        prefix=CASE_ID,
        query=QUERY,
        read_count=5,
        lean=LEAN,
        multiple=True,
        controls=CONTROLS,
        categorical=categorical,
    ).source(root, geometry, world)


def proofs(geometry: Record, answers: dict[str, str], evidence: Record) -> list[str]:
    return NUMERIC_RECIPE.proofs(geometry, answers, evidence) + [
        theorem(
            f"{CASE_ID}_early_counterworld",
            f"EarlyAdmits {CASE_ID}_base_observed {CASE_ID}_twin_world ∧ "
            f"verdicts {CASE_ID}_base_world ≠ verdicts {CASE_ID}_twin_world",
            "by unfold EarlyAdmits; decide",
        ),
    ]


LEAN = Path(__file__).resolve().parents[1] / "lean"
NUMERIC_RECIPE = create_room_recipe(
    prefix=CASE_ID,
    query=QUERY,
    read_count=5,
    lean=LEAN,
    multiple=True,
    controls=CONTROLS,
)
RECIPE = replace(NUMERIC_RECIPE, source=source, proofs=proofs)
