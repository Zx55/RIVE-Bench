"""Lock harness predictions before reading the matching labels."""

import json
from collections import Counter
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, sha, write_json
from spatial_benchmark.evaluation.packets import gold


def score(output: Path) -> None:
    config = read_json(output / "run.json")
    detailed = config.get("provider") in {"codex", "opencode", "deepseek"}
    observations = []
    for row in config["cases"]:
        receipt = output / "responses" / f"{row['number']:03}" / "result.json"
        if not receipt.is_file():
            continue
        result = read_json(receipt)
        if (result["manifest_sha256"], result["case_id"], result["model"]) != (
            row["manifest_sha256"],
            row["case_id"],
            config["model"],
        ):
            raise ValueError(f"Harness receipt does not match case {row['number']}.")
        observations.append(
            {
                "number": row["number"],
                "receipt_sha256": sha(receipt.read_bytes()),
                "prediction": result["prediction"],
                "status": result["status"],
                "answer_stage": result.get("answer_stage", "primary"),
                "exploration_seconds": result.get("exploration_seconds"),
                "followup_seconds": result.get("followup_seconds"),
                "usage": result.get("usage"),
                "reported_usd": result["reported_usd"],
                "started_utc": result["started_utc"],
                "finished_utc": result["finished_utc"],
                "seconds": result["seconds"],
            }
            | (
                {
                    "tier": row["tier"],
                    "dispatch_queue_seconds": result.get("dispatch_queue_seconds"),
                    "primary_usage": (result.get("primary") or {}).get("usage"),
                }
                if detailed
                else {}
            )
        )
    lock = output / "prediction-lock.json"
    write_json(lock, observations)
    rows = {row["number"]: row for row in config["cases"]}
    entries = []
    for row in observations:
        label = gold(rows[row["number"]])
        verdict = (
            row["status"]
            if row["status"] != "parsed"
            else ("correct" if row["prediction"] == label else "wrong")
        )
        entries.append(row | {"answer": label, "status": verdict})
    money = [row["reported_usd"] for row in entries if row["reported_usd"] is not None]
    summary = {
        "model": config["model"],
        "resolved_model": config["resolved_model"],
        "frozen_cases": len(rows),
        "receipts": len(entries),
        "statuses": dict(Counter(row["status"] for row in entries)),
        "answer_stages": dict(Counter(row["answer_stage"] for row in entries)),
        "reported_cost_items": len(money),
        "reported_usd": sum(money) if money else None,
        "started_utc": min((row["started_utc"] for row in entries), default=None),
        "finished_utc": max((row["finished_utc"] for row in entries), default=None),
        "prediction_lock_sha256": sha(lock.read_bytes()),
    }
    if detailed:
        counts = Counter(row["tier"] for row in rows.values())
        tiers = {
            tier: dict(Counter(row["status"] for row in entries if row["tier"] == tier))
            for tier in counts
        }
        summary.update(
            provider=config["provider"],
            intended_accuracy=sum(row["status"] == "correct" for row in entries)
            / len(rows),
            undispatched=len(rows) - len(entries),
            tier_counts={
                tier: {"intended": counts[tier], "statuses": tiers[tier]}
                for tier in counts
            },
        )
    write_json(output / "scores.json", summary | {"items": entries})
    print(json.dumps(summary, indent=2))
