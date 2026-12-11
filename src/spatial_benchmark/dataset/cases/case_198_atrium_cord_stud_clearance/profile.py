"""Private structural profile from the sufficient native originals."""

from spatial_benchmark.dataset.authoring.difficulty import (
    AliasWitness,
    DifficultyProfile,
    FinalJudgment,
    Step,
)

PROFILE = DifficultyProfile(
    packet_sha256="2d09b9044d4cfae72c6d57a0efd305136798157a95680a41fb5bdde3cae542e7",
    sources=(
        "Two candidate anchor sockets on different side walls and levels. One fitted locking collar.",
        "Overhead atrium photograph registers brass floor strips, both studs on the same plan point and the hook and silver eyelet.",
        "Open-side railing photograph registers the four stud heights and the two elevated fixed end fittings, without showing the fitted socket.",
    ),
    steps=(
        Step(
            "socket",
            "B2",
            ("v1",),
            "Recover the socket retained by the installed collar.",
            AliasWitness(
                "Both socket sites can take the same locking collar.",
                "The other fitted socket yields BC.",
                "The pictured gold collar wraps the upper socket.",
            ),
        ),
        Step(
            "coordinates",
            "J",
            ("v2", "v3"),
            "Register the stud centers and the eyelet and hook on independent plan and side axes.",
        ),
        Step(
            "query",
            "Q",
            ("socket", "coordinates"),
            "Determine which finite studs intrude along either of the intended straight spans.",
        ),
    ),
    query_level=2,
    source_positions=(2, 3, 4),
    interfaces=("silver intermediate eyelet",),
    topology="The query tests the two intended geometric spans before any obstacle bends the cord. The native finite machined studs are cylinders, each containing the central 0.27 m sphere and contained by a 0.39 m sphere. Both admitted intersections enter the inner bounds. Each refuted span misses even the enclosing bounds.",
    judgment=FinalJudgment("feasibility"),
)
