"""Reconstruct shadow coverage from photographs and write standard Lean claims."""

from copy import deepcopy
from json import dumps, loads
from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import Record
from spatial_benchmark.dataset.packets.originals import (
    VARIANTS,
    image_path,
    original_images,
)
from spatial_benchmark.verification.lean.options import option_name
from spatial_benchmark.verification.recipe import Recipe

from spatial_benchmark.dataset.cases.case_069_nursery_shade_fraction.geometry import (
    evaluate,
)
from spatial_benchmark.dataset.cases.case_069_nursery_shade_fraction.layout import (
    CASE_ID,
    QUERY,
    geometry,
)
from .measure import measure

STATES = {"base": "base", "twin": "04"}
LETTERS = "ABCD"
Band = list[int]
Rectangle = list[Band]


def add(a: Band, b: Band) -> Band:
    return [a[0] + b[0], a[1] + b[1]]


def sub(a: Band, b: Band) -> Band:
    return [a[0] - b[1], a[1] - b[0]]


def mul(a: Band, b: Band) -> Band:
    corners = [x * y for x in a for y in b]
    return [min(corners), max(corners)]


def least(a: Band, b: Band) -> Band:
    return [min(a[0], b[0]), min(a[1], b[1])]


def most(a: Band, b: Band) -> Band:
    return [max(a[0], b[0]), max(a[1], b[1])]


def pos(a: Band) -> Band:
    return most(a, [0, 0])


def cut(a: Rectangle, b: Rectangle) -> Rectangle:
    left, bottom = most(a[0], b[0]), most(a[1], b[1])
    return [
        left,
        bottom,
        most(left, least(a[2], b[2])),
        most(bottom, least(a[3], b[3])),
    ]


def area(a: Rectangle) -> Band:
    return mul(pos(sub(a[2], a[0])), pos(sub(a[3], a[1])))


def union(a: Rectangle, b: Rectangle) -> Band:
    left = pos(sub(least(b[2], a[0]), b[0]))
    right = pos(sub(b[2], most(b[0], a[2])))
    middle = pos(sub(least(b[2], a[2]), most(b[0], a[0])))
    bottom = pos(sub(least(b[3], a[1]), b[1]))
    top = pos(sub(b[3], most(b[1], a[3])))
    height = pos(sub(b[3], b[1]))
    return add(
        add(area(a), mul(add(left, right), height)), mul(middle, add(bottom, top))
    )


def project(r: Rectangle, dx: Band, dy: Band) -> Rectangle:
    return [
        add(mul(n, [1000, 1000]), offset)
        for n, offset in zip(r, (dx, dy, dx, dy), strict=True)
    ]


def option_guards(b: Record) -> Record:
    ux, uy = [mul(b["upperH"], b[k]) for k in ("sx", "sy")]
    lx, ly = [mul(b["lowerH"], b[k]) for k in ("sx", "sy")]
    if b["second"]:
        lx = add(lx, mul([1000, 1000], b["stop"]))
    upper = project(b["upper"], ux, uy)
    lower = project(b["lower"], lx, ly)
    out = {}
    for key in LETTERS:
        t = project(b["beds"][key], [0, 0], [0, 0])
        pa, pb = cut(t, upper), cut(t, lower)
        together = union(pa, pb)
        denominator = area(t)
        guard = sub(add(together, together), denominator)
        if denominator[0] <= 0:
            raise ValueError(f"Invalid uncertain bed area {key}: {denominator}")
        out[key] = {
            "positive": guard[0] > 0,
            "guard": guard,
            "area_fraction": [
                together[0] / denominator[1],
                together[1] / denominator[0],
            ],
        }
    return out


def coordinate_paths(letter: str) -> list[tuple]:
    basic = [(k,) for k in ("sx", "sy", "upperH", "lowerH", "stop")]
    boards = [(k, i) for k in ("upper", "lower") for i in range(4)]
    return basic + boards + [("beds", letter, i) for i in range(4)]


def band_at(bands: Record, path: tuple) -> Band:
    for key in path:
        bands = bands[key]
    return bands


def subbands(bands: Record, path: tuple, limits: Band) -> Record:
    copy = deepcopy(bands)
    band_at(copy, path)[:] = limits
    return copy


def certified_partition(
    bands: Record, letter: str, yes: bool, depth: int = 0
) -> tuple[list, Band, int]:
    """Split one observed input at a time until all interval leaves have the same sign."""
    guard = option_guards(bands)[letter]["guard"]
    if guard[0] > 0 if yes else guard[1] < 0:
        return [], guard, 1
    if depth >= 22:
        raise ValueError(f"Projected area for {letter} is unresolved: {guard}.")
    best = None
    for i, path in enumerate(coordinate_paths(letter)):
        low, high = band_at(bands, path)
        if high - low < 2:
            continue
        mid = (low + high) // 2
        left = subbands(bands, path, [low, mid])
        right = subbands(bands, path, [mid, high])
        gl, gr = (option_guards(s)[letter]["guard"] for s in (left, right))
        score = min(gl[0], gr[0]) if yes else -max(gl[1], gr[1])
        if best is None or score > best[0]:
            best = score, i, mid, left, right
    if best is None:
        raise ValueError(f"The smallest source subbox leaves {letter} unresolved.")
    _, i, mid, left, right = best
    a, ga, na = certified_partition(left, letter, yes, depth + 1)
    b, gb, nb = certified_partition(right, letter, yes, depth + 1)
    return [i, mid, a, b], [min(ga[0], gb[0]), max(ga[1], gb[1])], na + nb


def tree_lean(tree: list) -> str:
    if not tree:
        return "Tree.leaf"
    i, mid, left, right = tree
    return f"(Tree.split {i} ({mid}) {tree_lean(left)} {tree_lean(right)})"


def labels(arch: Record) -> dict[str, str]:
    return {
        v: evaluate(arch["authored_layout"]["worlds"][k])["answer"]
        for v, k in STATES.items()
    }


def check_geometry(config: Record, arch: Record) -> list[str]:
    if (
        config != geometry()
        or config != arch["authored_layout"]
        or arch["stage"] != "dressed"
    ):
        raise ValueError("The approved six-world geometry is required.")
    rows = arch["captures"]
    if len(rows) != 30 or {(r["state"], r["role"]) for r in rows} != {
        (k, i) for k in config["worlds"] for i in range(1, 6)
    }:
        raise ValueError("The six complete five-view capture sets are required.")
    if not all(r["cpu_cycles"] and r["size_px"] == [1440, 1140] for r in rows):
        raise ValueError("Unexpected rendered evidence format.")
    if any(not evaluate(w)["answer"] for w in config["worlds"].values()):
        raise ValueError("Every world requires a strict shaded-area decision.")
    return [
        "Central marks at the physical chart pin centers share the labelled signed site grid. The two board and preinstallation bed photographs are grid-registered independently.",
        "The post is vertical and its foot and the terminal shadow below its top determine the requested signed sunlight displacement.",
        "Each shade board is horizontal and contributes a projected rectangle at its marked height. The lower board moves horizontally to the occupied stop without turning.",
        "The threshold applies to the union of the two projected footprints inside each marked ground rectangle.",
    ]


def measured_bands(photos: Record) -> Record:
    post, high, low, fit, bed = [photos[str(i)] for i in range(1, 6)]
    return dict(
        sx=post["slope"][0],
        sy=post["slope"][1],
        upperH=high["height_mm"],
        lowerH=low["height_mm"],
        stop=low["shift_mm"],
        upper=high["rectangle_mm"],
        lower=low["rectangle_mm"],
        beds=bed["beds"],
        second=fit["fits_second_stop"],
    )


def source(root: Path, _config: Record, arch: Record) -> Record:
    originals = original_images(root)
    links = loads((root / "private/native-to-neutral.json").read_text())
    rows = {(r["state"], r["role"]): r for r in arch["captures"]}
    reading = {}
    expected = labels(arch)
    for variant in VARIANTS:
        setting = STATES[variant]
        reading[variant] = {}
        if [i["view"] for i in originals[variant]] != list(range(1, 6)):
            raise ValueError(
                "Originals must match the five experimental capture roles."
            )
        for size, key in ((None, "native"), (768, "solver768")):
            photos = {}
            for capture in originals[variant]:
                role = capture["view"]
                raw = links[variant][f"{role:02d}"]
                row = rows[setting, role]
                if (
                    raw["neutral_png_sha256"] != capture["sha256"]
                    or raw["native_png_sha256"] != row["sha256"]
                ):
                    raise ValueError("Original source hash chain is broken.")
                photo = measure(image_path(root, capture["path"]), row, size)
                if (
                    size is None
                    and photo["raster_rgb_sha256"] != raw["decoded_rgb_sha256"]
                ):
                    raise ValueError(
                        "Measured image no longer equals decoded native pixels."
                    )
                photos[str(role)] = photo
            bands = measured_bands(photos)
            checks = option_guards(bands)
            for letter, result in checks.items():
                yes = letter in expected[variant]
                tree, guard, leaves = certified_partition(bands, letter, yes)
                result.update(
                    tree=tree, partition_guard=guard, leaves=leaves, positive=yes
                )
            reading[variant][key] = {
                "measurements": photos,
                "bands": bands,
                "options": checks,
            }
    return loads(
        dumps(
            {
                "readings": reading,
                "raw_to_neutral": links,
                "physical_assumptions": check_geometry(_config, arch),
                "calibration": "The indicated grid positions and heights are printed in the photographs. Locators select pixel neighborhoods only. Actual cap, bed, height and board signals support the intervals at native and 768 pixels independently.",
            }
        )
    )


def exact(w: Record) -> Record:
    return {
        "sx": round(w["sun_run_per_height"][0] * 1000),
        "sy": round(w["sun_run_per_height"][1] * 1000),
        "upperH": round(w["elevations"][0] * 1000),
        "lowerH": round(w["elevations"][1] * 1000),
        "stop": round(w["lower_seats"][1][0] * 1000),
        "upper": [round(x * 1000) for x in w["upper_board"]],
        "lower": [round(x * 1000) for x in w["lower_template"]],
        "beds": {k: [round(x * 1000) for x in w["trays"][k]] for k in LETTERS},
        "second": bool(w["occupied_seat"]),
    }


def value(a: list | int | bool) -> str:
    if isinstance(a, bool):
        return str(a).lower()
    if isinstance(a, int):
        return f"({a})" if a < 0 else str(a)
    return "⟨" + ", ".join(value(x) for x in a) + "⟩"


def encode(name: str, w: Record, is_site: bool) -> str:
    fields = "\n".join(
        f"  {k} := {value(w[k])}"
        for k in ("sx", "sy", "upperH", "lowerH", "stop", "upper", "lower", "second")
    )
    beds = "\n".join(
        f"    | {i} => {value(w['beds'][k])}" for i, k in enumerate(LETTERS)
    )
    return (
        f"def {name} : {'Site' if is_site else 'Shape Band'} where\n"
        f"{'  s := 1' + chr(10) if is_site else ''}{fields}\n  bed i := match i with\n{beds}"
    )


def theorem(name: str, head: str, body: str) -> str:
    return f"theorem {name} {head} := by\n  {body}\n#print axioms {name}\n"


def more(target: str, index: int, yes: bool) -> str:
    p = f"{target}.more {index}"
    return p if yes else f"¬ {p}"


def proofs(conf: Record, answers: dict[str, str], source: Record) -> list[str]:
    cmd = ["open Nursery", "set_option maxRecDepth 2000", "set_option maxHeartbeats 0"]
    for state, w in conf["worlds"].items():
        key = "nominal" if state == "base" else f"change{state}"
        cmd.append(encode(key, exact(w), True))
        result = evaluate(w)["answer"]
        if state != "base":
            cmd.append(
                theorem(
                    f"{key}_retains_other_roles",
                    f": nominal.retains {key} {int(state)}",
                    "decide",
                )
            )
        for i, k in enumerate(LETTERS):
            cmd.append(
                theorem(
                    f"{key}_option_{k.lower()}",
                    f": {more(key, i, k in result)}",
                    "decide",
                )
            )
    for variant, state in STATES.items():
        exact_key = "nominal" if state == "base" else f"change{state}"
        for size, reading in source["readings"][variant].items():
            prefix = (
                f"{CASE_ID}_{variant}"
                if size == "native"
                else f"{CASE_ID}_{variant}_768"
            )
            chart = prefix + "Bands"
            cmd.append(encode(chart, reading["bands"], False))
            cmd.append(
                theorem(f"{prefix}_nonvacuous", f": {exact_key}.fits {chart}", "decide")
            )
            cmd.append(
                theorem(
                    f"{prefix}_positive_projection_denom",
                    f"(p : Site) (fit : p.fits {chart}) : 0 < 1000*(p.s*p.s)",
                    "exact positiveProjectionDenominator p fit.1",
                )
            )
            for i, k in enumerate(LETTERS):
                yes = k in answers[variant]
                goal = f"(p : Site) (fit : p.fits {chart}) : {more('p', i, yes)}"
                name = option_name(prefix, k)
                tree = reading["options"][k]["tree"]
                certified = "supported" if yes else "excluded"
                if tree:
                    tree_name = f"{name}_partition"
                    cmd.append(f"def {tree_name} : Tree := {tree_lean(tree)}")
                    proof = f"exact tree{certified.capitalize()} {tree_name} fit (by decide)"
                else:
                    proof = f"exact {certified} fit (by decide)"
                cmd.append(theorem(name, goal, proof))
            conjunction = " ∧ ".join(
                more("p", i, k in answers[variant]) for i, k in enumerate(LETTERS)
            )
            args = ", ".join(f"{option_name(prefix, k)} p fit" for k in LETTERS)
            cmd.append(
                theorem(
                    prefix + "_source",
                    f"(p : Site) (fit : p.fits {chart}) : {conjunction}",
                    f"exact ⟨{args}⟩",
                )
            )
        exact_verdict = " ∧ ".join(
            more(exact_key, i, k in answers[variant]) for i, k in enumerate(LETTERS)
        )
        args = ", ".join(f"{exact_key}_option_{k.lower()}" for k in LETTERS)
        cmd.append(
            theorem(f"{CASE_ID}_{variant}_gt", f": {exact_verdict}", f"exact ⟨{args}⟩")
        )
    return cmd


RECIPE = Recipe(
    query=QUERY,
    prefix=CASE_ID,
    source=source,
    proofs=proofs,
    check_geometry=check_geometry,
    labels=labels,
    lean_sources=Path(__file__).resolve().parents[1] / "lean",
    multiple_select=True,
)
