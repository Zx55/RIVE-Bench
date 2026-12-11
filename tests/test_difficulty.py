"""Check the structural rubric and frozen-packet ranking."""

from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Self
import unittest
from unittest.mock import patch

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.dataset.authoring.difficulty import (
    LEGACY_RUBRIC,
    DifficultyProfile,
    FinalJudgment,
    Step,
    score_profile,
)
from spatial_benchmark.dataset.authoring.pipeline import snapshot_config
from spatial_benchmark.dataset.authoring.registry import CASES
from spatial_benchmark.dataset.difficulty import FrozenItem, rank_items, score_item
from spatial_benchmark.dataset.cases.case_018_entryway_mirror.profile import PROFILE
from spatial_benchmark.dataset.cases.case_015_scenery_rack.profile import (
    PROFILE as RACK_PROFILE,
)
from spatial_benchmark.evaluation.answer import PROTOCOL
from spatial_benchmark.evaluation.client import CONTEXT, question_prompt
from spatial_benchmark.evaluation.cohort import build_report as build_accuracy_report
from spatial_benchmark.evaluation.providers import model_settings


class DifficultyTests(unittest.TestCase):
    def test_integer_weighted_score(self: Self) -> None:
        score = score_profile(PROFILE, rubric=LEGACY_RUBRIC)
        self.assertEqual((score.core, score.load, score.total), (155, 15, 170))
        self.assertEqual(score_profile(RACK_PROFILE, rubric=LEGACY_RUBRIC).joins, 2)

    def test_motion_scores_final_events_without_counting_them_in_depth(
        self: Self,
    ) -> None:
        profile = DifficultyProfile(
            sources=("Keyed pivot and stops", "Installed obstacle"),
            steps=(
                Step("pose", "I", ("v1",), "Locate the body relative to the pivot."),
                Step("clearance", "I", ("pose", "v2"), "Find the interior extreme."),
                Step("answer", "Q", ("clearance",), "Check the full sweep."),
            ),
            query_level=4,
            interfaces=("pivot to obstacle",),
            judgment=FinalJudgment(
                "interior_events",
                shortcut="Check the two end poses.",
                witness="Both ends clear the barrier and the middle contacts it.",
                query_steps=("clearance",),
            ),
        )
        score = score_profile(profile)
        self.assertEqual((score.dependency, score.query, score.total), (1, 3, 55))
        self.assertEqual(score_profile(profile, rubric=LEGACY_RUBRIC).dependency, 2)
        self.assertEqual(score_profile(replace(profile, judgment=None)).query, 2)

        with self.assertRaisesRegex(ValueError, "motion judgment needs"):
            score_profile(replace(profile, judgment=FinalJudgment("interior_events")))
        with self.assertRaisesRegex(ValueError, "cannot supply a hidden-state step"):
            score_profile(
                replace(
                    profile, judgment=replace(profile.judgment, query_steps=("pose",))
                )
            )

    def test_rank_uses_quantiles_and_deterministic_ties(self: Self) -> None:
        score = score_profile(PROFILE)
        scored = [
            (FrozenItem(number, f"case-{number}", "easy", "", 3, Path()), score)
            for number in reversed(range(1, 41))
        ]
        ranked = rank_items(scored)
        self.assertEqual([item.number for item, _, _ in ranked], list(range(1, 41)))
        self.assertEqual(
            [tier for _, _, tier in ranked],
            ["hard"] * 12 + ["medium"] * 16 + ["easy"] * 12,
        )

    def test_frozen_views_must_be_on_answer_dependencies(self: Self) -> None:
        with self.assertRaisesRegex(ValueError, "Every frozen original"):
            score_profile(replace(PROFILE, sources=(*PROFILE.sources, "Unused view")))

    def test_augmented_packet_scores_the_sufficient_subset(self: Self) -> None:
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            images = []
            for position in range(1, 5):
                path = root / f"{position:02d}.png"
                data = f"image {position}".encode()
                path.write_bytes(data)
                images.append({"path": path.name, "sha256": sha(data)})
            manifest = root / "item.json"
            write_json(manifest, {"images": images})
            packet_hash = sha(manifest.read_bytes())
            case = CASES["entryway_mirror"]
            profile = replace(
                PROFILE, packet_sha256=packet_hash, source_positions=(1, 3, 4)
            )
            item = FrozenItem(1, case.id, "medium", packet_hash, 4, root)

            with patch.dict(
                CASES, {case.id: replace(case, difficulty_profile=profile)}
            ):
                self.assertEqual(score_item(item), score_profile(PROFILE))

            invalid = replace(profile, source_positions=(1, 3, 5))
            with patch.dict(
                CASES, {case.id: replace(case, difficulty_profile=invalid)}
            ):
                with self.assertRaisesRegex(ValueError, "refers outside the packet"):
                    score_item(item)

    def test_alias_requires_answer_changing_witness(self: Self) -> None:
        profile = DifficultyProfile(
            sources=("One view", "Another view"),
            steps=(
                Step("target", "B2", ("v1", "v2"), "Resolve target identity."),
                Step("answer", "Q", ("target",), "Check the query."),
            ),
            query_level=1,
        )
        with self.assertRaisesRegex(ValueError, "Missing alias witness"):
            score_profile(profile)

    def test_profile_stays_out_of_scene_snapshot(self: Self) -> None:
        case = CASES["entryway_mirror"]
        self.assertIs(case.difficulty_profile, PROFILE)
        self.assertEqual(
            snapshot_config(case),
            snapshot_config(replace(case, difficulty_profile=None)),
        )

    def test_tier_accuracy_requires_exact_packet_and_prompt(self: Self) -> None:
        with TemporaryDirectory() as temporary:
            root = Path(temporary)
            models = ("qwen", "sol")
            item = {"question": "What fits?", "options": {"A": "A", "B": "B"}}
            manifest = root / "item.json"
            write_json(manifest, item)
            packet_sha = sha(manifest.read_bytes())
            prompt_sha = sha(question_prompt(item).encode())
            proof = root / "proof.json"
            write_json(
                proof,
                {
                    "case_id": "test",
                    "source_results": {"base": "conditional"},
                    "archived_answers": {"base": "A"},
                },
            )
            row = {"number": 1, "case_id": "test", "manifest_sha256": packet_sha}
            board, ranking, output = (
                root / name for name in ("board.json", "ranked.json", "accuracy.json")
            )
            write_json(
                board, {"cases": [row | {"item": str(root), "proof": str(proof)}]}
            )
            write_json(
                ranking,
                {
                    "rubric": "structural-v2",
                    "cases": [row | {"packet_sha256": packet_sha, "tier": "medium"}],
                },
            )

            lock = root / "prediction-lock.json"
            result = {"status": "parsed", "prediction": "A", "result_sha256": "receipt"}
            write_json(lock, {"001": {model: result for model in models}})
            write_json(
                root / "scores.json",
                {
                    "prediction_lock_sha256": sha(lock.read_bytes()),
                    "items": [
                        {"number": 1, "answer": "A"}
                        | {model: result | {"status": "correct"} for model in models}
                    ],
                },
            )
            request = row | {"prompt_sha256": prompt_sha}
            config = {
                "protocol": PROTOCOL,
                "qwen_context": CONTEXT,
                "settings": {model: model_settings(model) for model in models},
            }
            for field in ("manifest_sha256", "prompt_sha256"):
                write_json(
                    root / "run.json", config | {"cases": [request | {field: "stale"}]}
                )
                build_accuracy_report(board, ranking, [root], output)
                self.assertEqual(
                    read_json(output)["summary"]["medium"]["models"]["sol"]["missing"],
                    [1],
                )

            write_json(root / "run.json", config | {"cases": [request]})
            build_accuracy_report(board, ranking, [root], output)
            self.assertEqual(
                read_json(output)["summary"]["medium"]["models"]["sol"]["correct"], 1
            )
