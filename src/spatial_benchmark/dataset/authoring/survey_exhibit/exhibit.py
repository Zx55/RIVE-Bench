"""Reusable visual survey components for repository-native exhibit cases."""

from collections import Counter
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Self

from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.case import RenderPreset, View
from spatial_benchmark.dataset.packets.originals import VARIANTS, original_images
from spatial_benchmark.verification.lean.terms import theorem
from spatial_benchmark.verification.recipe import Recipe

Point2 = tuple[float, float]
Point3 = tuple[float, float, float]
Color = tuple[int, int, int]
INK: Color = (37, 45, 50)
MAT: Color = (181, 178, 157)
BRASS: Color = (212, 151, 55)
CREAM: Color = (236, 229, 205)
ORIGIN: Color = (42, 183, 193)
UNIT: Color = (222, 98, 131)
PAINT: tuple[Color, ...] = (
    (114, 144, 58),
    (33, 117, 184),
    (197, 89, 47),
    (149, 63, 154),
    (218, 159, 34),
    (136, 177, 188),
)
LETTERS = "ABCD"
RADIUS_PX = 3


@dataclass
class Plate:
    title: str
    width: float = 16
    height: float = 9
    shapes: list[Record] = field(default_factory=list)
    clues: dict[str, Record] = field(default_factory=dict)
    measurements: dict[str, Record] = field(default_factory=dict)

    def rect(
        self: Self,
        xy: Point2,
        size: Point2,
        color: Color,
        *,
        depth: float = 0.1,
        z: float = 0.1,
    ) -> None:
        self.shapes.append(
            dict(shape="box", xy=xy, size=size, color=color, depth=depth, z=z)
        )

    def disk(
        self: Self,
        xy: Point2,
        radius: float,
        color: Color,
        *,
        z: float = 0.19,
    ) -> None:
        self.shapes.append(dict(shape="disk", xy=xy, radius=radius, color=color, z=z))

    def strip(
        self: Self,
        start: Point2,
        end: Point2,
        color: Color,
        *,
        width: float = 0.07,
        z: float = 0.12,
        flush: bool = False,
    ) -> None:
        outline = dict(shape="strip", a=start, b=end, color=color, width=width, z=z)
        if flush:
            outline["flush"] = True
        self.shapes.append(outline)

    def label(
        self: Self,
        xy: Point2,
        value: str,
        *,
        size: float = 0.41,
        color: Color = INK,
        z: float | None = None,
    ) -> None:
        shape = dict(shape="label", xy=xy, text=value, color=color, size=size)
        if z is not None:
            shape["z"] = z
        self.shapes.append(shape)

    def stud(
        self: Self,
        key: str,
        xy: Point2,
        color: Color,
        *,
        radius: float = 0.13,
        z: float = 0.23,
    ) -> None:
        self.shapes.append(dict(shape="stud", xy=xy, radius=radius, color=color, z=z))
        self.clues[key] = {"xy": xy, "color": color, "radius": radius, "z": z}

    def measuring(
        self: Self,
        key: str,
        point: str,
        low: str,
        high: str,
        *,
        axis: str,
        units: int,
        value: int,
    ) -> None:
        p, a, b = (
            self.clues[tag]["xy"]["xy".index(axis)] for tag in (point, low, high)
        )
        if not b > a or abs(units * (p - a) / (b - a) - value) > 1e-6:
            raise ValueError(f"{key} does not agree with plate geometry.")
        self.measurements[key] = {
            "point": point,
            "low": low,
            "high": high,
            "axis": axis,
            "units": units,
            "value": value,
        }

    def record(self: Self) -> Record:
        return {
            "title": self.title,
            "width": self.width,
            "height": self.height,
            "shapes": self.shapes,
            "clues": self.clues,
            "measurements": self.measurements,
        }


def layout(
    names: tuple[str, ...],
    worlds: dict[str, dict[str, int]],
    build_plates: Callable[[str], list[Plate]],
    answer: Callable[[dict[str, int]], str],
) -> Record:
    return {
        "names": list(names),
        "worlds": {
            variant: {
                "witness": state,
                "answer": answer(state),
                "plates": [plate.record() for plate in build_plates(variant)],
            }
            for variant, state in worlds.items()
        },
    }


def create_case(
    *,
    case_id: str,
    title: str,
    question: str,
    options: dict[str, str],
    query: str,
    geometry: Callable[[], Record],
    count: int,
    profile: Any,
    prototype: Path,
) -> CaseDefinition:
    def build(
        config: Record, request: RenderRequest, preset: RenderPreset
    ) -> CaptureSession:
        from .exhibit_render import session

        return session(config, request, preset)

    def draw(_case: CaseDefinition, _layout: Record, root: Path) -> None:
        root.mkdir(parents=True, exist_ok=True)
        (root / "text-prototype.md").write_text(prototype.read_text())

    return CaseDefinition(
        id=case_id,
        title=title,
        question=question,
        options=options,
        layout=geometry,
        query=query,
        source_views=tuple(
            View(i, f"Survey plate {i}", (0, 0, 20), (0, 0, 0), 45, f"{i:02}")
            for i in range(1, count + 1)
        ),
        presets={
            "prototype": RenderPreset(900, 570, 4, 3),
            "realistic": RenderPreset(1220, 780, 5, 5),
            "dressed": RenderPreset(1220, 780, 5, 5, background_clutter=True),
        },
        hooks=CaseHooks(draw_text=draw, build_scene=build),
        supports_extra_clutter=True,
        difficulty_profile=profile,
    )


def marker(
    image: Image.Image, center: list[float], radius: float, expected_color: list[int]
) -> tuple[Point2, int]:
    x, y = map(round, center)
    search = int(radius + 3)
    x0, y0 = max(0, x - search), max(0, y - search)
    patch = image.crop((x0, y0, x + search + 1, y + search + 1))
    pixels = list(patch.getdata())
    accepted = [
        (x0 + i % patch.width, y0 + i // patch.width)
        for i, color in enumerate(pixels)
        if max(abs(a - b) for a, b in zip(color, expected_color, strict=True)) <= 4
    ]
    if len(accepted) < 12:
        histogram = Counter(pixels)
        raise ValueError(
            f"No measured center near {(x, y)} for {expected_color}: {histogram.most_common(3)}."
        )
    xs, ys = zip(*accepted, strict=True)
    center = ((min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2)
    if abs(center[0] - x) > 4 or abs(center[1] - y) > 4:
        raise ValueError(f"Marker shifted beyond allowed read near {(x, y)}: {center}.")
    return center, len(accepted)


def signed_interval(
    p: float, a: float, b: float, units: int, radius: float
) -> tuple[float, float]:
    direction = 1 if b > a else -1
    readings = [
        units * (p + dp - a - da) / (b + db - a - da)
        for dp in (-radius, radius)
        for da in (-radius, radius)
        for db in (-radius, radius)
        if direction * (b + db - a - da) > 0
    ]
    if len(readings) != 8:
        raise ValueError("Reference pitch is too short to normalize the raster.")
    return min(readings), max(readings)


def source(
    root: Path,
    geometry: Record,
    world: Record,
    read_count: int,
    categorical: Callable[[list[Record], Record], dict[str, int]] | None = None,
) -> Record:
    captures = {
        item["variant"]: {
            row["view"]: row
            for row in world["captures"]
            if row["variant"] == item["variant"]
        }
        for item in world["captures"]
    }
    observed = {}
    for variant, items in original_images(root).items():
        if len(items) != read_count:
            raise ValueError("Select all calibrated source views in order.")
        measures, visual = {}, {}
        plates = geometry["worlds"][variant]["plates"]
        for item in items:
            view_id = item["view"]
            shot = captures[variant][view_id]
            plate = plates[view_id - 1]
            if (
                shot["sha256"] != item["sha256"]
                or shot["findings"]["title"] != plate["title"]
            ):
                raise ValueError(
                    "The render receipt must bind the original survey plate."
                )
            path = root / item["path"]
            with Image.open(path) as opened:
                image = opened.convert("RGB")
            marks = {}
            for name, clue in plate["clues"].items():
                loc = shot["findings"]["marks"][name]
                center, pixels = marker(
                    image, loc["center"], loc["radius"], clue["color"]
                )
                marks[name] = [list(center), pixels]
            visual[str(view_id)] = {
                "sha256": sha(path.read_bytes()),
                "markers": marks,
                "marker_colors": {
                    name: clue["color"] for name, clue in plate["clues"].items()
                },
            }
            for key, spec in plate["measurements"].items():
                axis = "xy".index(spec["axis"])
                coordinates = [
                    marks[spec[field]][0][axis] for field in ("point", "low", "high")
                ]
                lo, hi = signed_interval(*coordinates, spec["units"], RADIUS_PX)
                value = round((lo + hi) / 2)
                if not value - 0.5 < lo <= hi < value + 0.5:
                    raise ValueError(f"Unresolved pitch bin for {key}: {(lo, hi)}.")
                if key in measures or value != spec["value"]:
                    raise ValueError(
                        f"Unexpected or duplicate raster reading {key}: {value}."
                    )
                measures[key] = {
                    "value": value,
                    "image": view_id,
                    "grid_interval": [round(lo, 6), round(hi, 6)],
                }
        if categorical is not None:
            measures.update(
                {
                    key: {"value": value, "kind": "indexed RGB observation"}
                    for key, value in categorical(plates, visual).items()
                }
            )
        expected = geometry["worlds"][variant]["witness"]
        if {key: row["value"] for key, row in measures.items()} != expected:
            raise ValueError(
                "Not every authored datum has an independently extracted image witness."
            )
        observed[variant] = {"measurement": measures, "visual": visual}

    return observed


def check_geometry(geometry: Record, world: Record) -> list[str]:
    if world["authored"] != geometry:
        raise ValueError("Rendered exhibit does not bind the authored world.")
    for variant in VARIANTS:
        if world[variant]["witness"] != geometry["worlds"][variant]["witness"]:
            raise ValueError(
                f"Rendered state {variant} differs from the checked state."
            )
    return ["The native Blender exhibit and query share the exact measured scene data."]


def literal_list(values: list[int]) -> str:
    return "[" + ", ".join(str(value) for value in values) + "]"


def create_recipe(
    *,
    prefix: str,
    query: str,
    read_count: int,
    lean: Path,
    multiple: bool,
    controls: dict[str, tuple[dict[str, int], str]],
    categorical: Callable[[list[Record], Record], dict[str, int]] | None = None,
) -> Recipe:
    def read(root: Path, geometry: Record, world: Record) -> Record:
        return source(root, geometry, world, read_count, categorical)

    def proofs(
        geometry: Record, answers: dict[str, str], evidence: Record
    ) -> list[str]:
        result = ["open Survey"]
        fields = geometry["names"]
        for variant, label in answers.items():
            name = f"{prefix}_{variant}"
            exact = geometry["worlds"][variant]["witness"]
            original = evidence[variant]["measurement"]
            world = literal_list([exact[key] for key in fields])
            appeared = literal_list([original[key]["value"] for key in fields])
            target = literal_list([int(letter in label) for letter in LETTERS])
            result += [
                f"def {name}_world : List Int := {world}",
                f"def {name}_observed : List Int := {appeared}",
                theorem(f"{name}_gt", f"verdicts {name}_world = {target}"),
                theorem(
                    f"{name}_source",
                    f"∀ candidate, SourceAdmits {name}_observed candidate → verdicts candidate = {target}",
                    "by\n  intro candidate h\n  rw [source_eq h]\n  decide",
                ),
            ]
            for i, letter in enumerate(LETTERS):
                value = int(letter in label)
                result.append(
                    theorem(
                        f"{name}_option_{letter.lower()}",
                        f"∀ candidate, SourceAdmits {name}_observed candidate → (verdicts candidate)[{i}]! = {value}",
                        "by\n  intro candidate h\n  rw [source_eq h]\n  decide",
                    )
                )
        for control, (state, label) in controls.items():
            target = literal_list([int(letter in label) for letter in LETTERS])
            values = literal_list([state[key] for key in fields])
            result.append(
                theorem(f"{prefix}_control_{control}", f"verdicts {values} = {target}")
            )
        return result

    return Recipe(
        query=query,
        prefix=prefix,
        source=read,
        proofs=proofs,
        check_geometry=check_geometry,
        lean_sources=lean,
        multiple_select=multiple,
    )
