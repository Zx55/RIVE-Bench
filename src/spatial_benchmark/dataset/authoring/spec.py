"""Case definitions and the extension points of the authoring pipeline."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from dataclasses import dataclass, field
from pathlib import Path
from typing import TYPE_CHECKING, Any, Self

from spatial_benchmark.dataset.authoring.difficulty import DifficultyProfile
from spatial_benchmark.dataset.case import INDOOR_PRESETS, RenderPreset, View
from spatial_benchmark.dataset.packets.originals import VARIANTS

if TYPE_CHECKING:
    from bpy.types import Object, Scene

Record = dict[str, Any]


@dataclass(frozen=True)
class RenderRequest:
    root: Path
    stage: str
    assets: Path | None = None
    samples: int | None = None
    extra_clutter: bool = False


@dataclass(frozen=True)
class Capture:
    variant: str
    view: View
    relative_path: Path
    private: bool


@dataclass(frozen=True)
class RenderedCapture:
    capture: Capture
    sha256: str
    camera: Record
    findings: Record


@dataclass(frozen=True)
class CaptureSession:
    """Own the Blender state and case hooks for one run of the shared loop."""

    prepare_capture: Callable[[Capture], Scene]
    inspect_capture: Callable[[Scene, Object, Capture], Record] | None = None
    after_capture: Callable[[Scene, Object, Capture, Path], None] | None = None
    finish_pool: Callable[[Path, list[RenderedCapture]], Record] | None = None


@dataclass(frozen=True)
class PoolReview:
    root: Path
    stage: str
    originals: dict[str, list[Record]]
    observations: Path | None


@dataclass(frozen=True)
class PoolAudit:
    """Case-specific additions to the candidate manifest and CLI review output."""

    fields: Record = field(default_factory=dict)
    verdict: Record | None = None
    admitted: bool = True
    selected_views: dict[str, list[int]] | None = None


@dataclass(frozen=True)
class CaseHooks:
    draw_text: Callable[[CaseDefinition, Record, Path], None] | None = None
    build_scene: (
        Callable[[Record, RenderRequest, RenderPreset], CaptureSession] | None
    ) = None
    review_pool: Callable[[CaseDefinition, PoolReview], PoolAudit] | None = None


@dataclass(frozen=True)
class CaseDefinition:
    id: str
    title: str
    question: str
    options: dict[str, str]
    layout: Callable[[], Record]
    query: str
    source_views: tuple[View, ...]
    private_views: tuple[View, ...] = ()
    prototype_views: tuple[View, ...] | None = None
    presets: dict[str, RenderPreset] = field(default_factory=INDOOR_PRESETS.copy)
    text_stage: Record = field(default_factory=dict)
    question_template: Record | None = None
    hooks: CaseHooks = field(default_factory=CaseHooks)
    root_is_pool: bool = False
    supports_samples: bool = True
    supports_extra_clutter: bool = False
    requires_assets: bool = False
    view_snapshot_keys: tuple[str, str] | None = None
    option_key: str = "options"
    difficulty_profile: DifficultyProfile | None = None

    def views(self: Self, stage: str) -> tuple[View, ...]:
        if stage == "prototype" and self.prototype_views is not None:
            return self.prototype_views
        return self.source_views

    def pool_path(self: Self, root: Path, stage: str) -> Path:
        return root if self.root_is_pool else root / stage / self.id

    def captures(self: Self, stage: str) -> Iterator[Capture]:
        sources = self.views(stage)
        views = (*sources, *self.private_views)
        ids = [view.id for view in views]
        if (
            not sources
            or len(set(ids)) != len(ids)
            or any(view_id < 1 for view_id in ids)
        ):
            raise ValueError(
                "The camera pool requires source views and distinct positive view IDs."
            )
        if len({view.name for view in views}) != len(views):
            raise ValueError("The camera pool requires distinct camera names.")
        if any(
            Path(view.stem).name != view.stem or view.stem in {".", ".."}
            for view in views
        ):
            raise ValueError("Capture filenames must be plain filename stems.")
        for variant in VARIANTS:
            for view in sources:
                yield Capture(variant, view, Path(variant) / f"{view.stem}.png", False)
            for view in self.private_views:
                yield Capture(
                    variant, view, Path("private") / f"{variant}-{view.stem}.png", True
                )
