"""Connected basin test geometry and five individually answer-changing worlds."""

from dataclasses import dataclass

OPTIONS = {s: f"Stop-board {s}" for s in "ABCD"}
QUESTION = (
    "Start with dry basins and no open drains. Hold the selected feed at the pictured water level. "
    "Test each stop-board separately, with the other openings left as shown. After the "
    "water settles, which boards leave water in the blue bay and keep the rust-red test floor dry? "
    "Select all that apply. One or more may be correct."
)
ROLES = (1, 2, 3, 4, 5, 6)
CORE = ROLES[:-1]
CELLS = ("J", "K", "L", "R", "B")
BLUE = "B"
RED = "R"
RIM_CM = 124
CREST_BAND_CM = 3
HEAD_BAND_CM = 3
COLORS = {
    "J": (204, 162, 92),
    "K": (123, 167, 135),
    "L": (186, 155, 179),
    "R": (172, 82, 57),
    "B": (68, 127, 160),
}


@dataclass(frozen=True)
class Reach:
    u: str
    v: str
    crest_cm: int
    label: str


@dataclass(frozen=True)
class World:
    feed: str = "J"
    head: int = 88
    west: int = 60
    east: int = 64
    seat: str = "K"

    def routes(self) -> tuple[Reach, ...]:
        return (
            Reach("J", "B", 28, "A"),
            Reach("J", "K", 28, "B"),
            Reach("K", "L", 28, "C"),
            Reach("L", "R", 28, "D"),
            Reach("J", "K", self.west, "west-weir"),
            Reach("L", self.seat, self.east, "east-gallery"),
        )

    def wet(self, blocked: str) -> set[str]:
        filled = {self.feed}
        frontier = [self.feed]
        open_routes = [
            edge
            for edge in self.routes()
            if edge.crest_cm < self.head and edge.label != blocked
        ]
        while frontier:
            here = frontier.pop()
            for edge in open_routes:
                a, b = edge.u, edge.v
                if b == here:
                    a, b = b, a
                if a == here and b not in filled:
                    filled.add(b)
                    frontier.append(b)
        return filled

    def answer(self) -> str:
        return "".join(
            gate
            for gate in OPTIONS
            if BLUE in self.wet(gate) and RED not in self.wet(gate)
        )


WORLD = {
    "base": World(),
    "1": World(feed="B"),
    "2": World(west=108),
    "3": World(east=108),
    "4": World(head=45),
    "5": World(seat="R"),
}


def audit() -> dict:
    data = {}
    for name, w in WORLD.items():
        dry_floors = all(path.crest_cm > 22 for path in w.routes())
        gap = min(abs(path.crest_cm - w.head) for path in w.routes())
        margin = gap - CREST_BAND_CM - HEAD_BAND_CM
        headroom = RIM_CM - w.head - HEAD_BAND_CM
        assert dry_floors and margin >= 9 and headroom >= 33
        data[name] = {
            "feed": w.feed,
            "head_cm": w.head,
            "crest_uncertainty_cm": CREST_BAND_CM,
            "head_uncertainty_cm": HEAD_BAND_CM,
            "minimum_gap_after_uncertainty_cm": margin,
            "headroom_after_uncertainty_cm": headroom,
            "routes": [vars(e) for e in w.routes()],
            "wet": {gate: sorted(w.wet(gate)) for gate in OPTIONS},
            "answer": w.answer(),
        }
    assert [value["answer"] for value in data.values()] == [
        "D",
        "AD",
        "BD",
        "CD",
        "BCD",
        "C",
    ]
    return data
