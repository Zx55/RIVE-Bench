"""Associate native RGB marks and derive robust rail and reach bands."""

from fractions import Fraction
from itertools import product
from math import ceil, floor, hypot
from pathlib import Path

from PIL import Image

from spatial_benchmark.dataset.artifacts import read_json, sha
from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.cases.case_023_gallery_gantry.layout import (
    LETTERS,
    SOURCE,
)
from spatial_benchmark.dataset.packets.originals import image_path, original_images

Band = list[int]
MARK_RADIUS = 2
ANCHOR_CHART_SPAN = 2100


def relative(numerator: int, denominator: int) -> Band:
    both = MARK_RADIUS * 2
    if denominator <= both:
        raise ValueError(
            "The two fixed stud plates must have distinct, separated centers."
        )
    values = [
        ANCHOR_CHART_SPAN * Fraction(numerator + dx, denominator + ds)
        for dx, ds in product((-both, both), repeat=2)
    ]
    return [floor(min(values)), ceil(max(values))]


def mean_rgb(image: Image.Image, x: int, y: int) -> tuple[float, float, float]:
    pixels = list(image.crop((x - 1, y - 1, x + 2, y + 2)).get_flattened_data())
    return tuple(
        sum(color[channel] for color in pixels) / len(pixels) for channel in range(3)
    )


def corroborate(image: Image.Image, label: str, point: list[int], role: int) -> None:
    x, y = point
    r, g, b = mean_rgb(image, x, y)
    span = 12 if role == 4 else 8
    if label in {"one", "three"}:
        neighbors = [mean_rgb(image, x + step, y) for step in (-span, span)]
        expected_warm = label == "three"
        valid = r - b > 17 and all(
            (nr - nb > 16) == expected_warm for nr, _, nb in neighbors
        )
    elif label in {"head", "lead_left", "lead_right"}:
        valid = b - r >= 44
    elif label == "rim":
        valid = r - g > 25 and g - b > 16
    elif label in LETTERS:
        outer = mean_rgb(image, x + 12, y)
        valid = max(r, g, b) < 145 and min(outer) > 170
    else:
        outside = mean_rgb(image, x + 12, y)
        valid = min(r, g, b) > 176 and min(r, g, b) - min(outside) > 28
    if not valid:
        raise ValueError(
            f"The RGB witness {label} at {point} lacks its expected native contrast."
        )


def frames(root: Path, observed: Record, world: Record) -> Record:
    rendered = {
        (row["variant"], row["view"]): row for row in world["captures_inspected"]
    }
    records = {}
    for variant, entries in original_images(root).items():
        if tuple(image["view"] for image in entries) != SOURCE:
            raise ValueError("The packet must retain all four source roles in order.")
        rows = []
        for image, row in zip(entries, observed["frames"][variant], strict=True):
            role = image["view"]
            evidence = rendered[variant, role]
            if (
                row["sha256"] != image["sha256"]
                or row["sha256"] != evidence["sha256"]
                or row["view"] != role
            ):
                raise ValueError(
                    "The native annotations are stale or associated with another capture."
                )
            if row["marks"].keys() != evidence["data"]["marks"].keys():
                raise ValueError("All relevant native features need annotated centers.")
            with Image.open(image_path(root, image["path"])) as original:
                if (
                    list(original.size) != evidence["data"]["native_size"]
                    or original.mode != "RGB"
                ):
                    raise ValueError("The calibrated native RGB size changed.")
                for label, point in row["marks"].items():
                    if (
                        len(point) != 2
                        or any(type(value) is not int for value in point)
                        or any(
                            abs(a - b) > MARK_RADIUS
                            for a, b in zip(
                                point, evidence["data"]["marks"][label], strict=True
                            )
                        )
                    ):
                        raise ValueError(
                            "The native reading and independent mesh datum differ by more than two pixels."
                        )
                    corroborate(original, label, point, role)
            rows.append(row["marks"])
        records[variant] = rows
    return records


def measure(chart: list[Record]) -> Record:
    def difference(row: Record, target: str, anchor: str) -> Band:
        return relative(
            row[target][0] - row[anchor][0], row["three"][0] - row["one"][0]
        )

    first, second, last, plan = chart
    offset = {
        stamp: [difference(row, "head", stamp) for row in (first, second)]
        for stamp in ("diamond", "round")
    }
    diamond = [
        max(b[0] for b in offset["diamond"]),
        min(b[1] for b in offset["diamond"]),
    ]
    if diamond[1] < diamond[0] or offset["round"][0][1] >= offset["round"][1][0]:
        raise ValueError(
            "The signed source offsets fail to identify one rigid arm owner."
        )
    stop = {stamp: difference(last, stamp, "one") for stamp in ("diamond", "round")}
    head = [stop["diamond"][0] + diamond[0], stop["diamond"][1] + diamond[1]]
    lead = difference(plan, "lead_right", "lead_left")
    sockets = {
        letter: {
            "x": difference(plan, letter, "one"),
            "depth": relative(
                plan[letter][1] - plan["rim"][1], plan["three"][0] - plan["one"][0]
            ),
        }
        for letter in LETTERS
    }
    ranges = {}
    for letter, axes in sockets.items():
        x, y = axes["x"], axes["depth"]
        if y[0] <= 0:
            raise ValueError(
                "The socket depth must lie on the visible bench side of the rim."
            )
        dx = [head[0] - x[1], head[1] - x[0]]
        lo = max(dx[0], -dx[1], 0)
        hi = max(abs(dx[0]), abs(dx[1]))
        ranges[letter] = [floor(hypot(lo, y[0])), ceil(hypot(hi, y[1]))]
    accepted = [label for label, band in ranges.items() if band[1] <= lead[0]]
    rejected = [label for label, band in ranges.items() if band[0] > lead[1]]
    if len(accepted) + len(rejected) != len(LETTERS) or not accepted:
        raise ValueError("Reach intervals straddle the measured cable length.")
    return {
        "offset_bands": offset,
        "final_carriage_bands": stop,
        "final_head_band": head,
        "lead_band": lead,
        "socket_bands": sockets,
        "range_bands": ranges,
        "answer": "".join(accepted),
    }


def source(root: Path, _layout: Record, world: Record) -> Record:
    annotations = root / "observations.json"
    observed = read_json(annotations)
    if observed["mark_radius_px"] != MARK_RADIUS or not observed["provenance"].strip():
        raise ValueError(
            "The source packet must identify the native marks and their reading tolerance."
        )
    reading = {
        variant: measure(rows)
        for variant, rows in frames(root, observed, world).items()
    }
    audit_path = root / "private" / "omission-audit.json"
    audit = read_json(audit_path)
    if audit["world_sha256"] != sha((root / "private" / "world.json").read_bytes()):
        raise ValueError("Matched omission audit refers to another evaluated world.")
    controls = audit["controls"]
    if set(controls) != {str(view) for view in SOURCE}:
        raise ValueError("The omission audit must cover each original exactly once.")
    digests = {
        row["view"]: row["sha256"]
        for row in world["captures_inspected"]
        if row["variant"] == "base"
    }
    answers = world["answers"]["base"]
    for omitted in SOURCE:
        row = controls[str(omitted)]
        images = [row["changed"], *row["retained"]]
        if (
            row["base"] != answers["base"]
            or row["alternate"] != answers[f"omit_{omitted}"]
            or row["alternate"] == row["base"]
            or row["changed"]["view"] != omitted
            or row["changed"]["exact_rgb"]
            or {pair["view"] for pair in row["retained"]} != set(SOURCE) - {omitted}
            or len(images) != len(SOURCE)
            or any(
                pair["primary_sha256"] != digests[pair["view"]]
                or pair["control_sha256"] != digests[10 * omitted + pair["view"]]
                for pair in images
            )
            or any(
                pair["peak_delta"] > 12
                or pair["pixels_over_three"] > 32
                or pair["mean_delta"] > 0.03
                or pair["local_mean"] > 0.75
                for pair in row["retained"]
            )
        ):
            raise ValueError(
                "The omission audit has stale image hashes or exceeds the reviewed RGB residual limits."
            )
    return {
        "annotations_sha256": sha(annotations.read_bytes()),
        "source_marks": observed,
        "source_premises": [
            "The rigid, fixed arm has one unchanged offset from its owner.",
            "Matching stud plates give a fixed x origin and x scale across front and overhead crops.",
            "The native overhead frame uses the same scale on both axes and the orange stripe marks zero depth.",
            "The head and sockets share connector height. An unobstructed straight run is sufficient.",
        ],
        "bands": reading,
        "omission_audit_sha256": sha(audit_path.read_bytes()),
    }
