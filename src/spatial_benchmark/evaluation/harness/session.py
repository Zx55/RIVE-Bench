"""The timed, two-stage session contract shared by harness adapters."""

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Protocol, Self

from spatial_benchmark.evaluation.harness.protocol import FINAL_PROMPT

Event = dict[str, Any]


class HarnessError(RuntimeError):
    """An attempt did not complete normally."""


class RouteUnavailable(HarnessError):
    """Pause admission on this route and leave undispatched cases resumable."""


@dataclass(frozen=True)
class Turn:
    answer: str
    status: str
    usage: Event | None = None
    error: str | None = None


class Session(Protocol):
    id: str

    async def start(self: Self, prompt: str, images: list[Path]) -> str: ...
    async def wait(self: Self, turn: str) -> Turn: ...
    async def interrupt(self: Self, turn: str) -> None: ...


async def explore(
    session: Session,
    prompt: str,
    images: list[Path],
    deadline: float,
) -> tuple[Turn | None, str | None]:
    if asyncio.get_running_loop().time() >= deadline:
        raise TimeoutError("Exploration ended before submitting a model turn.")

    # Preserve the turn ID if the provider acknowledges submission at cutoff.
    submission = asyncio.create_task(session.start(prompt, images))
    turn_id = None
    try:
        async with asyncio.timeout_at(deadline):
            turn_id = await asyncio.shield(submission)
            return await session.wait(turn_id), None
    except TimeoutError:
        turn_id = turn_id or await asyncio.wait_for(submission, 15)
        return None, turn_id
    finally:
        if not submission.done():
            submission.cancel()
            await asyncio.gather(submission, return_exceptions=True)


async def finalize(session: Session, turn_id: str) -> tuple[Turn, Turn]:
    # Bound interruption recovery independently of the uncapped answer-only turn.
    async with asyncio.timeout(30):
        await session.interrupt(turn_id)
        interrupted = await session.wait(turn_id)

    answer_id = await session.start(FINAL_PROMPT, [])
    return interrupted, await session.wait(answer_id)
