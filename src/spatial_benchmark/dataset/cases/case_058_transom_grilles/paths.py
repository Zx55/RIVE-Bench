"""Find equal-count masks with positive-width retained links and closures."""

from collections import deque
from pathlib import Path

N = 5
P = tuple[int, int]
Set = set[P]
ALL = {(x, y) for x in range(N) for y in range(N)}
START = (0, 2)
END = (4, 2)
ROOT = Path(__file__).resolve().parent


def neighbors(p: P) -> tuple[P, P, P, P]:
    x, y = p
    return (x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)


def path(m: Set, s: P = START, t: P = END) -> list[P]:
    if s not in m or t not in m:
        return []
    pending = deque([s])
    src = {s: None}
    while pending:
        node = pending.popleft()
        if node == t:
            track = []
            while node is not None:
                track.append(node)
                node = src[node]
            return track[::-1]
        for nxt in neighbors(node):
            if nxt in m and nxt not in src:
                src[nxt] = node
                pending.append(nxt)
    return []


def mirror(m: Set) -> Set:
    return {(4 - x, y) for x, y in m}


def some_patch(m: Set, s: P) -> Set:
    return {p for p in m if path(m, s, p)}


def local_patch(m: Set, start: P, steps: int) -> Set:
    nearby = {start}
    for _ in range(steps):
        nearby |= {q for p in nearby for q in neighbors(p) if q in m}
    return nearby


def edges(m: Set) -> int:
    return sum(sum(q in m for q in neighbors(p)) for p in m) // 2


def forest(m: Set) -> bool:
    unseen = set(m)
    components = 0
    while unseen:
        components += 1
        track = [unseen.pop()]
        while track:
            p = track.pop()
            for q in neighbors(p):
                if q in unseen:
                    unseen.remove(q)
                    track.append(q)
    return edges(m) == len(m) - components
