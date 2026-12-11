"""Private evidence profiles and the structural difficulty rubric."""

from dataclasses import dataclass
from typing import Literal, Self

RUBRIC = "structural-v2"
LEGACY_RUBRIC = "structural-v1"
Rubric = Literal["structural-v1", "structural-v2"]
StepKind = Literal["B0", "B1", "B2", "I", "J", "Q"]
Tier = Literal["easy", "medium", "hard"]
JudgmentKind = Literal[
    "lookup", "local", "feasibility", "swept_envelope", "interior_events"
]
JUDGMENT_LEVEL: dict[JudgmentKind, int] = {
    "lookup": 0,
    "local": 1,
    "feasibility": 2,
    "swept_envelope": 2,
    "interior_events": 3,
}
MOTION_JUDGMENTS = {"swept_envelope", "interior_events"}


@dataclass(frozen=True)
class AliasWitness:
    alternative: str
    effect: str
    decisive_cue: str
    nonlocal_resolution: bool = False


@dataclass(frozen=True)
class Step:
    key: str
    kind: StepKind
    inputs: tuple[str, ...]
    claim: str
    alias: AliasWitness | None = None


@dataclass(frozen=True)
class FinalJudgment:
    """Identify the final decision and, for motion, an answer-changing shortcut."""

    kind: JudgmentKind
    shortcut: str = ""
    witness: str = ""
    query_steps: tuple[str, ...] = ()


@dataclass(frozen=True)
class DifficultyProfile:
    """Sources follow sufficient-subset order and can be referenced as v1, v2, etc."""

    sources: tuple[str, ...]
    steps: tuple[Step, ...]
    query_level: int
    interfaces: tuple[str, ...] = ()
    topology: str = ""
    review_notes: tuple[str, ...] = ()
    packet_sha256: str | None = None
    source_positions: tuple[int, ...] | None = None
    judgment: FinalJudgment | None = None


@dataclass(frozen=True)
class DifficultyScore:
    binding: int
    dependency: int
    joins: int
    query: int
    layout: int
    views: int
    raw_depth: int
    binding_counts: tuple[int, int, int]
    join_count: int
    rubric: Rubric = RUBRIC
    judgment: JudgmentKind | None = None

    @property
    def core(self: Self) -> int:
        if self.rubric == LEGACY_RUBRIC:
            return 25 * self.binding + 20 * (self.dependency + self.joins + self.query)
        return 20 * self.dependency + 15 * (self.binding + self.joins) + 10 * self.query

    @property
    def load(self: Self) -> int:
        if self.rubric == LEGACY_RUBRIC:
            return 10 * self.layout + 5 * self.views
        return 5 * self.layout + 3 * self.views

    @property
    def total(self: Self) -> int:
        return self.core + self.load


def score_profile(
    profile: DifficultyProfile, *, rubric: Rubric = RUBRIC
) -> DifficultyScore:
    """Score the shortest reviewed solution graph under the selected rubric."""
    if rubric not in {RUBRIC, LEGACY_RUBRIC}:
        raise ValueError(f"Unknown difficulty rubric: {rubric}.")
    if not profile.sources or any(not source.strip() for source in profile.sources):
        raise ValueError("A profile must name the clue in each original image.")
    positions = profile.source_positions
    if positions is not None and (
        len(positions) != len(profile.sources)
        or any(type(position) is not int or position < 1 for position in positions)
        or tuple(sorted(set(positions))) != positions
    ):
        raise ValueError(
            "Use distinct, ordered positions for the sufficient originals."
        )
    if not profile.steps or profile.steps[-1].kind != "Q":
        raise ValueError("A profile must end at its geometric query.")
    if not 0 <= profile.query_level <= 4:
        raise ValueError("The query level must be within 0–4.")
    if any(not name.strip() for name in profile.interfaces) or len(
        set(profile.interfaces)
    ) != len(profile.interfaces):
        raise ValueError("Use distinct names for the required layout interfaces.")

    judgment = profile.judgment
    absorbed = set()
    if judgment is not None:
        if judgment.kind not in JUDGMENT_LEVEL:
            raise ValueError(f"Unknown final judgment: {judgment.kind}.")
        if judgment.kind in MOTION_JUDGMENTS and (
            not judgment.shortcut.strip() or not judgment.witness.strip()
        ):
            raise ValueError("A motion judgment needs a shortcut and checked witness.")
        absorbed = set(judgment.query_steps)
        if len(absorbed) != len(judgment.query_steps) or not absorbed <= {
            step.key for step in profile.steps if step.kind == "I"
        }:
            raise ValueError("Final query steps must be distinct derived relations.")

    views = {f"v{i}" for i in range(1, len(profile.sources) + 1)}
    weighted_depth = dict.fromkeys(views, 0)
    raw_depth = weighted_depth.copy()
    inference_depth = weighted_depth.copy()
    counts = dict.fromkeys(("B0", "B1", "B2", "I", "J", "Q"), 0)
    coupled_alias = False

    for step in profile.steps:
        if (
            not step.key.strip()
            or step.key in raw_depth
            or not step.inputs
            or not step.claim.strip()
        ):
            raise ValueError(f"Invalid or duplicate step {step.key!r}.")
        if step.kind not in counts or not set(step.inputs) <= raw_depth.keys():
            raise ValueError(f"Invalid step kind or dependency at {step.key!r}.")
        if len(set(step.inputs)) != len(step.inputs) or (
            step.kind == "J" and len(step.inputs) < 2
        ):
            raise ValueError(f"Invalid inputs at {step.key!r}.")
        if step.kind == "B2":
            if step.alias is None or not all(
                detail.strip()
                for detail in (
                    step.alias.alternative,
                    step.alias.effect,
                    step.alias.decisive_cue,
                )
            ):
                raise ValueError(f"Missing alias witness at {step.key!r}.")
            coupled_alias |= step.alias.nonlocal_resolution
        elif step.alias is not None:
            raise ValueError(f"Only B2 steps take an alias witness at {step.key!r}.")
        if (
            absorbed.intersection(step.inputs)
            and step.key not in absorbed
            and step.kind != "Q"
        ):
            raise ValueError("A final query step cannot supply a hidden-state step.")

        cost = int(step.kind not in {"B0", "Q"})
        weighted_depth[step.key] = cost + max(weighted_depth[p] for p in step.inputs)
        inference_depth[step.key] = cost * (step.key not in absorbed) + max(
            inference_depth[p] for p in step.inputs
        )
        raw_depth[step.key] = 1 + max(raw_depth[p] for p in step.inputs)
        counts[step.kind] += 1

    if counts["Q"] != 1:
        raise ValueError("A profile must contain exactly one final query.")
    answer = profile.steps[-1].key
    needed = {answer}
    for step in reversed(profile.steps):
        if step.key not in needed:
            raise ValueError(f"Step {step.key!r} is outside the answer dependencies.")
        needed.update(step.inputs)
    if not views <= needed:
        raise ValueError("Every frozen original must contribute to the reviewed graph.")

    binding_counts = counts["B0"], counts["B1"], counts["B2"]
    if rubric == RUBRIC:
        return DifficultyScore(
            binding=min(3, counts["B2"]),
            dependency=min(6, inference_depth[answer]),
            joins=min(3, counts["J"]),
            query=min(2, profile.query_level)
            if judgment is None
            else JUDGMENT_LEVEL[judgment.kind],
            layout=min(3, len(profile.interfaces)),
            views=min(3, max(0, len(views) - 2)),
            raw_depth=raw_depth[answer],
            binding_counts=binding_counts,
            join_count=counts["J"],
            rubric=rubric,
            judgment=None if judgment is None else judgment.kind,
        )

    if coupled_alias:
        binding = 4
    elif counts["B2"] or counts["B1"] >= 2:
        binding = 3
    elif counts["B1"]:
        binding = 2
    else:
        binding = int(bool(counts["B0"]))

    return DifficultyScore(
        binding=binding,
        dependency=min(4, weighted_depth[answer]),
        joins=(0, 2, 3, 4)[min(counts["J"], 3)],
        query=profile.query_level,
        layout=min(4, len(profile.interfaces) + bool(profile.topology.strip())),
        views=sum(len(views) >= threshold for threshold in (3, 4, 7, 9)),
        raw_depth=raw_depth[answer],
        binding_counts=binding_counts,
        join_count=counts["J"],
        rubric=rubric,
    )
