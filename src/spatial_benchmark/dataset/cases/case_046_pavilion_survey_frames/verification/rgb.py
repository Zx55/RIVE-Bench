"""Independent RGB chart from manually located visible target features."""

from itertools import permutations
from pathlib import Path

import numpy as np
from PIL import Image

from spatial_benchmark.dataset.authoring.spec import Record

ORDER = ("coral", "blue", "green", "ivory")
# Native pixel marks made against fixture photographs. These identify visible
# features and do not use renderer poses, points, or option labels.
OPEN = {
    1: {
        "ends": [(398, 511), (1112, 489)],
        "gold": [(549, 500), (598, 500)],
        "silver": [(669, 499), (840, 496)],
        "groups": [1, 1],
    },
    2: {
        "ends": [(469, 612), (1036, 408)],
        "gold": [(886, 460), (922, 445)],
        "silver": [(666, 543), (713, 528), (803, 494), (847, 477)],
        "groups": [2, 2],
    },
}
ASSEMBLED = {
    "upper": {
        "line": [(418, 209), (929, 340)],
        "front": [(450, 230), (1002, 370)],
        "silver": [(603, 253), (733, 291)],
        "groups": [1, 1],
    },
    "lower": {
        "line": [(472, 798), (897, 633)],
        "front": [(404, 837), (824, 623)],
        "silver": [(606, 743), (649, 721), (708, 699), (752, 683)],
        "groups": [2, 2],
    },
}
FRAMES = {
    4: {
        "A": [(177, 575), (531, 535), (436, 685), (382, 325)],
        "B": [(951, 601), (1315, 623), (1088, 749), (1119, 386)],
    },
    5: {
        "C": [(229, 683), (584, 634), (313, 525), (375, 345)],
        "D": [(914, 655), (1263, 709), (1194, 551), (1125, 370)],
    },
}


def pixels(path: Path) -> np.ndarray:
    with Image.open(path) as im:
        if im.size != (1500, 1120) or im.mode not in ("RGB", "RGBA"):
            raise ValueError(f"Unexpected fixture original {path}.")
        return np.asarray(im.convert("RGB"), dtype=np.int16)


def around(image: np.ndarray, center: tuple[int, int], half: int = 6) -> np.ndarray:
    x, y = center
    return image[y - half : y + half + 1, x - half : x + half + 1]


def patch_rgb(image: np.ndarray, center: tuple[int, int], half: int = 6) -> list[int]:
    return [int(x) for x in np.median(around(image, center, half), axis=(0, 1))]


def target(image: np.ndarray, position: tuple[int, int], window: int) -> Record:
    patch = around(image, position, 18)
    r, g, b = patch.transpose(2, 0, 1)
    colors = {
        "coral": (r >= g + 32) & (r >= b + 32),
        "blue": (b >= r + 26) & (b >= g + 16),
        "green": (g >= r + 15) & (g >= b + 27),
    }
    vivid = colors["coral"] | colors["blue"] | colors["green"]
    colors["ivory"] = (
        (~vivid)
        & (patch.min(axis=2) >= 170)
        & (patch.max(axis=2) - patch.min(axis=2) <= 32)
    )
    counts = {name: int(np.count_nonzero(mask)) for name, mask in colors.items()}
    tone = max(counts, key=lambda key: counts[key])
    if counts[tone] < 440:
        raise ValueError(
            f"The exposed target colors are ambiguous near {position}: {counts}."
        )
    rgb = [int(value) for value in np.median(patch[colors[tone]], axis=0)]
    x, y = position
    return {
        "color": tone,
        "native_center": [x, y],
        "center_rgb": rgb,
        "color_pixels": counts[tone],
        "x": [x - window, x + window],
        "y": [image.shape[0] - y - window, image.shape[0] - y + window],
    }


def gold_mask(patch: np.ndarray) -> np.ndarray:
    r, g, b = patch.transpose(2, 0, 1)
    return (r >= 177) & (r > g + 12) & (g > b + 19) & (g > 135)


def silver_count(image: np.ndarray, spots: list[tuple[int, int]]) -> list[int]:
    out = []
    for spot in spots:
        p = around(image, spot, 7)
        enough = (p.min(axis=2) >= 172) & (p.max(axis=2) - p.min(axis=2) <= 32)
        out.append(int(np.count_nonzero(enough)))
    if min(out) < 35:
        raise ValueError(
            f"A silver collar core has too little independent support: {out}."
        )
    return out


def open_bar(image: np.ndarray, role: int, window: int) -> Record:
    spec = OPEN[role]
    data = [target(image, p, window) for p in spec["ends"]]
    if len({d["color"] for d in data}) != 2:
        raise ValueError("Two differently painted survey centers are required.")
    gold = [int(np.count_nonzero(gold_mask(around(image, p, 8)))) for p in spec["gold"]]
    if min(gold) < 65:
        raise ValueError(f"The uncovered indexed end lacks two gold rings: {gold}.")
    gold_center = np.array(spec["gold"]).mean(axis=0)
    distances = [float(np.linalg.norm(np.array(p) - gold_center)) for p in spec["ends"]]
    if abs(distances[0] - distances[1]) < 150:
        raise ValueError("Open bar index is too close to the midpoint.")
    index = distances.index(min(distances))
    return {
        "groups": spec["groups"],
        "silver_pixels": silver_count(image, spec["silver"]),
        "gold_pixels": gold,
        "index_color": data[index]["color"],
        "other_color": data[1 - index]["color"],
        "targets": data,
    }


def end_face(image: np.ndarray, part: str, number: int) -> Record:
    point = ASSEMBLED[part]["front"][number]
    rgb = patch_rgb(image, point, 12)
    light = min(rgb) >= 171 and max(rgb) - min(rgb) <= 59
    dark = max(rgb) <= 163
    if light == dark:
        raise ValueError(
            f"An outer or inner boot disk is not distinguishable at {part}/{number}: {rgb}."
        )
    return {"face_pixels": list(point), "rgb": rgb, "outer_closed_face": bool(light)}


def line_gold(image: np.ndarray, endpoints: list[tuple[int, int]]) -> list[int]:
    a, b = map(np.array, endpoints)
    output = []
    for t0, t1 in ((0.15, 0.34), (0.66, 0.85)):
        columns = np.linspace(t0, t1, 32)
        stations = [(a + t * (b - a)).round().astype(int).tolist() for t in columns]
        found = sum(
            int(np.count_nonzero(gold_mask(around(image, tuple(p), 4))))
            for p in stations
        )
        output.append(found)
    return output


def mount(image: np.ndarray) -> dict[str, Record]:
    result = {}
    for part, spec in ASSEMBLED.items():
        ends = [end_face(image, part, i) for i in (0, 1)]
        close = [i for i, r in enumerate(ends) if r["outer_closed_face"]]
        if len(close) != 1:
            raise ValueError("Each carrier must expose only one closed outward face.")
        gold = line_gold(image, spec["line"])
        if max(gold) < 300 or min(gold) > max(gold) * 0.15:
            raise ValueError(f"The gold index is ambiguous for the {part} bar: {gold}.")
        result[part] = {
            "groups": spec["groups"],
            "silver_pixels": silver_count(image, spec["silver"]),
            "gold_pixels": gold,
            "gold_end": gold.index(max(gold)),
            "near_end": close[0],
            "end_faces": ends,
            "axis_endpoints": [list(p) for p in spec["line"]],
        }
    upper_range = [
        min(r[1] for r in result["upper"]["axis_endpoints"]),
        max(r[1] for r in result["upper"]["axis_endpoints"]),
    ]
    lower_range = [
        min(r[1] for r in result["lower"]["axis_endpoints"]),
        max(r[1] for r in result["lower"]["axis_endpoints"]),
    ]
    if lower_range[0] - upper_range[1] < 130:
        raise ValueError(
            "The supported high and low carrier bands overlap in the mounted photograph."
        )
    return result


def gaps(p: Record, q: Record, r: Record, rightward: bool) -> list[int]:
    if rightward:
        return [
            q["x"][0] - p["x"][1],
            r["x"][0] - p["x"][1],
            p["y"][0] - q["y"][1],
            r["y"][0] - p["y"][1],
        ]
    return [
        p["x"][0] - q["x"][1],
        p["x"][0] - r["x"][1],
        q["y"][0] - p["y"][1],
        p["y"][0] - r["y"][1],
    ]


def inversions(sequence: list[int]) -> int:
    return sum(
        first > last for i, first in enumerate(sequence) for last in sequence[i + 1 :]
    )


def frame_observations(image: np.ndarray, role: int, window: int) -> dict[str, Record]:
    result = {}
    for frame, marks in FRAMES[role].items():
        read = [target(image, p, window) for p in marks]
        if set(r["color"] for r in read) != set(ORDER):
            raise ValueError(f"Frame {frame} lacks distinct target colors.")
        # The first three native marks are on targets in three visible cups.
        # The fourth target has no cup and its struts rise from all three beds.
        grounded = read[:3]
        apex = read[3]
        if apex["y"][0] - max(b["y"][1] for b in grounded) < 95:
            raise ValueError(f"Frame {frame} has a visually ambiguous apex.")
        candidates = []
        for points in permutations(grounded):
            for lr in (False, True):
                clearance = min(gaps(*points, lr))
                if clearance > 0:
                    candidates.append((clearance, lr, points))
        if not candidates:
            raise ValueError(
                f"Frame {frame} has no robust middle-height triangle pivot."
            )
        clearance, lr, points = max(candidates, key=lambda triple: triple[0])
        order = [ORDER.index(p["color"]) for p in (*points, apex)]
        result[frame] = {
            "vertices": read,
            "ordered_support": list(points),
            "window_px": window,
            "order": order,
            "toward_right": lr,
            "min_strict_gap_px": clearance,
            "positive_hand": inversions(order) % 2 == 0,
        }
    return result


def color_vector(
    archive: Record, real: Record, name: str, ordered: tuple[str, str]
) -> list[bool]:
    if archive["groups"] != real["groups"] or set(ordered) != {
        archive["index_color"],
        archive["other_color"],
    }:
        raise ValueError(
            f"The color inventory or shaft identity of the installed {name} bar changed."
        )
    first = (
        real["gold_end"]
        if ordered[0] == archive["index_color"]
        else 1 - real["gold_end"]
    )
    # The actual x coordinate increases to the right and depth increases away.
    return [first == 0, first == real["near_end"]]


def read_packet(paths: dict[int, Path], window: int = 7) -> Record:
    images = {j: pixels(path) for j, path in paths.items()}
    upper, lower = open_bar(images[1], 1, window), open_bar(images[2], 2, window)
    installed = mount(images[3])
    bearings = color_vector(
        lower, installed["lower"], "lower", ("coral", "blue")
    ) + color_vector(upper, installed["upper"], "upper", ("green", "ivory"))
    if bearings[0] == bearings[1] and bearings[2] != bearings[3]:
        mount_positive = bearings[1] == bearings[2]
    else:
        raise ValueError(
            "Observed mounting axes do not separate the mixed products by sign."
        )
    frames = frame_observations(images[4], 4, window) | frame_observations(
        images[5], 5, window
    )
    correct = "".join(
        k for k, value in frames.items() if value["positive_hand"] == mount_positive
    )
    return {
        "upper_archive": upper,
        "lower_archive": lower,
        "mount": installed,
        "bearings": bearings,
        "mount_positive": mount_positive,
        "frames": frames,
        "answer": correct,
        "assumptions": [
            "The common colors are fixed to their carriers and the six labeled distances agree by public premise.",
            "The matched silver groups identify each physical carrier. The gold index and pale outer cap fix its direction jointly with the left-right terminal positions.",
            "The strong opaque shaft-end form and hardware prevent the interior marker color from changing any mounted RGB cue.",
            "Each three-cup group is level and photographed from above; the sole remaining ball is above it. The right/away/up frames preserve orientation, with a positive scale from the supported triangle's image-plane winding to its floor winding.",
        ],
    }
