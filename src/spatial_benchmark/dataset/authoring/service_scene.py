"""Shared native scene capture and RGB evidence for service-space cases."""

from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Self

from PIL import Image

from spatial_benchmark.dataset.artifacts import sha
from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile
from spatial_benchmark.dataset.authoring.spec import (
    CaptureSession,
    CaseDefinition,
    CaseHooks,
    Record,
    RenderRequest,
)
from spatial_benchmark.dataset.authoring.survey_exhibit.exhibit import (
    create_recipe,
    marker,
)
from spatial_benchmark.dataset.case import Point, RenderPreset, View
from spatial_benchmark.dataset.packets.originals import original_images
from spatial_benchmark.verification.recipe import Recipe

Color = tuple[int, int, int]
PALETTE: tuple[Color, ...] = (
    (35, 128, 171),
    (188, 125, 39),
    (55, 144, 91),
    (170, 79, 66),
    (135, 96, 162),
    (51, 65, 75),
    (244, 226, 177),
    (110, 132, 135),
)
INK = (39, 47, 52)
STONE = (169, 171, 162)
TIMBER = (140, 111, 83)
BASE = (112, 126, 128)


@dataclass
class Space:
    solids: list[Record] = field(default_factory=list)
    shots: list[Record] = field(default_factory=list)
    marks: dict[str, Record] = field(default_factory=dict)
    lighting: tuple[float, float] | None = None

    def box(
        self: Self, point: Point, size: Point, color: Color, name: str = "Fixture"
    ) -> None:
        self.solids.append(
            dict(kind="box", point=point, size=size, color=color, name=name)
        )

    def cylinder(
        self: Self,
        point: Point,
        radius: float,
        height: float,
        color: Color,
        name: str = "Collar",
    ) -> None:
        self.solids.append(
            dict(
                kind="cylinder",
                point=point,
                radius=radius,
                height=height,
                color=color,
                name=name,
            )
        )

    def beam(
        self: Self,
        start: Point,
        end: Point,
        width: float,
        color: Color,
        name: str = "Rail",
    ) -> None:
        self.solids.append(
            dict(
                kind="beam",
                start=start,
                end=end,
                width=width,
                color=color,
                name=name,
            )
        )

    def floor(
        self: Self,
        center: tuple[float, float],
        size: tuple[float, float],
        z: float = 0,
        color: Color = STONE,
    ) -> None:
        self.box((*center, z - 0.18), (*size, 0.36), color, "Concrete floor")

    def label(
        self: Self,
        text: str,
        point: Point,
        size: float = 0.30,
        *,
        face: str = "top",
        color: Color = INK,
    ) -> None:
        self.solids.append(
            dict(
                kind="text",
                text=text,
                point=point,
                size=size,
                face=face,
                color=color,
            )
        )

    def mark(
        self: Self,
        key: str,
        point: Point,
        color: Color,
        radius: float = 0.13,
        *,
        face: str = "top",
    ) -> None:
        self.marks[key] = dict(point=point, color=color, radius=radius, face=face)
        self.solids.append(dict(kind="mark", name=key, **self.marks[key]))

    def shot(
        self: Self,
        eye: Point,
        target: Point,
        width: float,
        *keys: str,
        ceiling: float | None = None,
        height_pixels: int | None = None,
        yaw: float | None = None,
    ) -> None:
        shot = dict(eye=eye, target=target, width=width, keys=keys, ceiling=ceiling)
        if height_pixels is not None:
            shot["height_pixels"] = height_pixels
        if yaw is not None:
            shot["yaw"] = yaw
        self.shots.append(shot)

    def lamp(
        self: Self, point: Point, target: Point, energy: float, radius: float
    ) -> None:
        self.solids.append(
            dict(kind="lamp", point=point, target=target, energy=energy, radius=radius)
        )

    def clutter(
        self: Self,
        point: Point,
        color: Color = TIMBER,
        size: Point = (0.65, 0.48, 0.50),
    ) -> None:
        self.solids.append(dict(kind="clutter", point=point, color=color, size=size))

    def record(self: Self) -> Record:
        record = dict(solids=self.solids, shots=self.shots, marks=self.marks)
        if self.lighting is not None:
            record["lighting"] = self.lighting
        return record


def make_layout(
    fields: tuple[str, ...],
    worlds: dict[str, dict[str, int]],
    draw: Callable[[dict[str, int]], Space],
    decide: Callable[[dict[str, int]], str],
) -> Record:
    return {
        "names": list(fields),
        "worlds": {
            variant: {"witness": state, "answer": decide(state), **draw(state).record()}
            for variant, state in worlds.items()
        },
    }


def make_case(
    *,
    case_id: str,
    title: str,
    question: str,
    options: dict[str, str],
    query: str,
    layout: Callable[[], Record],
    count: int,
    profile: DifficultyProfile,
    prototype: Path,
) -> CaseDefinition:
    def draw(_case: CaseDefinition, _layout: Record, output: Path) -> None:
        output.mkdir(parents=True, exist_ok=True)
        (output / "text-prototype.md").write_text(prototype.read_text())

    def build(
        config: Record, _request: RenderRequest, preset: RenderPreset
    ) -> CaptureSession:
        from spatial_benchmark.dataset.authoring.service_scene_render import session

        return session(config, preset)

    return CaseDefinition(
        id=case_id,
        title=title,
        question=question,
        options=options,
        query=query,
        layout=layout,
        source_views=tuple(
            View(i, f"Camera {i}", (0, 0, 20), (0, 0, 0), 45)
            for i in range(1, count + 1)
        ),
        presets={
            "prototype": RenderPreset(800, 520, 3, 3),
            "realistic": RenderPreset(1120, 760, 5, 5),
            "dressed": RenderPreset(1120, 760, 5, 5, background_clutter=True),
        },
        hooks=CaseHooks(draw_text=draw, build_scene=build),
        supports_extra_clutter=True,
        difficulty_profile=profile,
    )


def observations(root: Path, geometry: Record, world: Record, count: int) -> Record:
    shots = {(row["variant"], row["view"]): row for row in world["captures"]}
    result = {}
    for variant, originals in original_images(root).items():
        if len(originals) != count:
            raise ValueError("The source packet has the wrong number of originals.")
        authored = geometry["worlds"][variant]
        values = {}
        for item in originals:
            view = item["view"]
            row = shots[variant, view]
            path = root / item["path"]
            if (
                sha(path.read_bytes()) != row["sha256"]
                or row["sha256"] != item["sha256"]
            ):
                raise ValueError("The rendered and released originals differ.")
            marks = {}
            with Image.open(path) as opened:
                image = opened.convert("RGB")
                for key in authored["shots"][view - 1]["keys"]:
                    region = row["findings"]["marks"][key]
                    color = authored["marks"][key]["color"]
                    center, pixels = marker(
                        image, region["center"], region["radius"], color
                    )
                    marks[key] = {
                        "center": list(center),
                        "pixels": pixels,
                        "rgb": color,
                    }
            values[str(view)] = {"sha256": item["sha256"], "marks": marks}
        result[variant] = values
    return result


def scene_recipe(
    *,
    prefix: str,
    query: str,
    count: int,
    lean: Path,
    multiple: bool,
    controls: dict[str, tuple[dict[str, int], str]],
    decode: Callable[[Record], dict[str, int]],
    audit: Callable[[Record], Record] | None = None,
) -> Recipe:
    base = create_recipe(
        prefix=prefix,
        query=query,
        read_count=count,
        lean=lean,
        multiple=multiple,
        controls=controls,
    )

    def read(root: Path, geometry: Record, world: Record) -> Record:
        result = {}
        for variant, evidence in observations(root, geometry, world, count).items():
            values = decode(evidence)
            if values != geometry["worlds"][variant]["witness"]:
                raise ValueError(
                    f"{variant} originals disagree with the world: {values}"
                )
            result[variant] = {
                "measurement": {k: {"value": v} for k, v in values.items()},
                "visual": evidence,
                **({"calibration": audit(evidence)} if audit else {}),
            }
        return result

    return Recipe(
        query=query,
        prefix=prefix,
        source=read,
        proofs=base.proofs,
        check_geometry=base.check_geometry,
        lean_sources=lean,
        multiple_select=multiple,
    )


def point(shot: Record, key: str) -> tuple[float, float]:
    return tuple(shot["marks"][key]["center"])


def paint(shot: Record, key: str) -> int:
    return PALETTE.index(tuple(shot["marks"][key]["rgb"]))
