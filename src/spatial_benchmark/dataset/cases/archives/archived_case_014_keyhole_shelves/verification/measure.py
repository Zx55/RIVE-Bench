"""Turn visible bracket marks into signed movement and aperture-size intervals."""

from math import ceil, floor

from spatial_benchmark.dataset.authoring.spec import Record

from ..layout import OPTIONS, RIVET_OFFSET

PIXEL_CENTER_ERROR = 1.25
RIM_ERROR = 0.42

Band = tuple[float, float]


def area(a: float, error: float = PIXEL_CENTER_ERROR) -> Band:
    return a - error, a + error


def diff(a: Band, b: Band) -> Band:
    return a[0] - b[1], a[1] - b[0]


def div(a: Band, b: Band) -> Band:
    if b[0] <= 0:
        raise ValueError("The two visible rivets do not provide a resolved scale.")
    values = [v / w for v in a for w in b]
    return min(values), max(values)


def pixel_scale(mark: Record) -> Band:
    spans = [
        diff(area(right[0]), area(left[0])) for left, right in mark["rivet_span_px"]
    ]
    denominator = 2 * RIVET_OFFSET * 1000
    return (
        min(bound[0] for bound in spans) / denominator,
        max(bound[1] for bound in spans) / denominator,
    )


def outward(a: Band) -> list[int]:
    return [floor(a[0]), ceil(a[1])]


def measure(mark: Record) -> Record:
    names = mark["overview"]["row_names_top_to_bottom"]
    result = {}
    sizes = {}
    for side in ("left", "right"):
        marks = mark[side]
        scale = pixel_scale(marks)
        sizes[side] = {
            term: list(div(area(marks[f"{term}_px"], RIM_ERROR), scale))
            for term in ("head_radius", "opening_radius", "slot_half_height")
        }
        offsets = (
            div(diff(area(row["head_px"][0]), area(row["hole_px"][0])), scale)
            for row in marks["rows"]
        )
        result[side] = {
            name: outward(span) for name, span in zip(names, offsets, strict=True)
        }

    return {
        "travel_mm": {
            letter: [result["left"][name], result["right"][name]]
            for letter, name in OPTIONS.items()
        },
        "hardware_mm": sizes,
    }
