"""Track the subscription allowance without treating tokens as cash billing."""

import asyncio
import json
from datetime import UTC, datetime
from pathlib import Path
from typing import Self

from spatial_benchmark.evaluation.harness.codex.backend import AppServer
from spatial_benchmark.evaluation.harness.session import Event, RouteUnavailable


def active_limits(snapshot: Event) -> list[Event]:
    buckets = snapshot.get("rateLimitsByLimitId") or {}
    # The generic bucket is authoritative for ordinary Codex usage; retain the
    # whole response in the receipt for separately metered allowances.
    limit = buckets.get("codex") or snapshot.get("rateLimits") or {}
    return [limit[key] for key in ("primary", "secondary") if limit.get(key)]


class Quota:
    def __init__(self: Self, server: AppServer, output: Path, floor: float) -> None:
        self.server = server
        self.receipt = output / "quota.jsonl"
        self.floor = floor
        self.lock = asyncio.Lock()
        self.finished = 0
        self.paused: str | None = None

    async def record(self: Self, stage: str) -> None:
        try:
            async with asyncio.timeout(20):
                reply = await self.server.request("account/rateLimits/read", {})
        except TimeoutError as exc:
            raise RouteUnavailable("Codex quota receipt timed out.") from exc

        limits = active_limits(reply)
        snapshot = {key: value for key, value in reply.items() if key != "accountId"}
        with self.receipt.open("a") as stream:
            stream.write(
                json.dumps(
                    {
                        "stage": stage,
                        "utc": datetime.now(UTC).isoformat(),
                        "finished_in_run": self.finished,
                        "snapshot": snapshot,
                    }
                )
                + "\n"
            )
        if not limits or reply.get("ordinaryUsageAllowed") is False:
            self.paused = "Codex included usage is unavailable."
        elif any(100 - window["usedPercent"] <= self.floor for window in limits):
            self.paused = (
                f"Codex included allowance reached the {self.floor:g}% reserve."
            )

    async def completed(self: Self) -> None:
        async with self.lock:
            self.finished += 1
            if self.finished == 3 or self.finished % 12 == 0:
                await self.record("progress")

    def check(self: Self) -> None:
        if self.paused:
            raise RouteUnavailable(self.paused)
