"""Render a small RGB survey and its matched control packets."""

from dataclasses import dataclass, replace
from math import dist
from pathlib import Path
from sys import argv
from typing import Self

from PIL import Image, ImageDraw

from spatial_benchmark.dataset.artifacts import sha, write_json

Point = tuple[int, int]
Colour = tuple[int, int, int]

SLOTS = (-260, -25, 210)
SOCKETS = (
    ("A", "Amber socket", (-315, 95), (232, 138, 30)),
    ("B", "Teal socket", (185, 110), (34, 148, 145)),
    ("C", "Blue socket", (100, 200), (44, 100, 206)),
    ("D", "Purple socket", (-50, 110), (126, 75, 170)),
)
OPTIONS = {key: name for key, name, _, _ in SOCKETS}
QUESTION = (
    "Find the module in Image 1 with an orange status lens and horizontal vents. "
    "Image 2 shows the opposite side of that cabinet with the cable runs exposed. "
    "Each run starts directly behind its own module and ends at one rear jack. "
    "The cabinet ends carry the same brass fastener groups in all three images. "
    "Image 3 shows the rear jacks, the fixed sockets, and a separate extension lead "
    "laid straight. The jack centers and socket centers are at the same height. "
    "Which sockets can the extension lead connect directly to the jack that serves "
    "the chosen module? Test each socket on its own. The lead may have slack. "
    "Select all that apply."
)

FRAME = (54, 63, 65)
PANEL = (101, 115, 113)
BRASS = (217, 178, 105)
ORANGE = (237, 143, 37)
SIZE = (900, 570)


@dataclass(frozen=True)
class World:
    # Status lens colors are fixed; the front grille determines the target bay.
    vents_horizontal: tuple[bool, bool, bool] = (True, False, True)
    jack_for_bay: tuple[int, int, int] = (1, 0, 2)
    lead_length: int = 155

    def distances(self: Self) -> dict[str, float]:
        orange_bays = range(2)
        (target,) = (bay for bay in orange_bays if self.vents_horizontal[bay])
        jack = (SLOTS[self.jack_for_bay[target]], 0)
        return {key: dist(jack, socket) for key, _, socket, _ in SOCKETS}


def disk(
    draw: ImageDraw.ImageDraw,
    centre: Point,
    radius: int,
    colour: Colour,
    *,
    outline: Colour | None = None,
) -> None:
    x, y = centre
    draw.ellipse(
        (x - radius, y - radius, x + radius, y + radius),
        fill=colour,
        outline=outline,
        width=3,
    )


def fasteners(draw: ImageDraw.ImageDraw, y: int, *, reverse: bool) -> None:
    single, double = (804, 96) if reverse else (96, 804)
    for x in (single, double - 10, double + 10):
        disk(draw, (x, y), 7, BRASS, outline=FRAME)


def cabinet_face() -> tuple[Image.Image, ImageDraw.ImageDraw]:
    image = Image.new("RGB", SIZE, (215, 210, 197))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((60, 60, 840, 492), 24, fill=FRAME)
    draw.rounded_rectangle((73, 72, 827, 480), 19, fill=PANEL)
    return image, draw


def front(world: World) -> Image.Image:
    image, draw = cabinet_face()
    fasteners(draw, 105, reverse=False)
    for bay, slot in enumerate(SLOTS):
        x = 450 + slot
        draw.rounded_rectangle(
            (x - 91, 150, x + 91, 392), 15, fill=(63, 73, 75), outline=FRAME, width=4
        )
        lens = ORANGE if bay < 2 else (89, 190, 194)
        disk(draw, (x, 222), 22, lens, outline=FRAME)
        for offset in (-22, 0, 22):
            vent = (
                (x - 45, 310 + offset, x + 45, 310 + offset)
                if world.vents_horizontal[bay]
                else (x + offset, 265, x + offset, 355)
            )
            draw.line(vent, fill=(25, 31, 35), width=9)
        draw.rectangle((x - 52, 405, x + 52, 423), fill=(160, 165, 148))
    return image


def jacket(draw: ImageDraw.ImageDraw, points: list[Point]) -> None:
    draw.line(points, fill=(149, 161, 149), width=27, joint="curve")
    draw.line(points, fill=(35, 44, 48), width=17, joint="curve")
    draw.line(points, fill=(65, 75, 80), width=5, joint="curve")


def rear(world: World) -> Image.Image:
    image, draw = cabinet_face()
    fasteners(draw, 105, reverse=True)
    for bay, target in enumerate(world.jack_for_bay):
        start, finish = 450 - SLOTS[bay], 450 - SLOTS[target]
        jacket(draw, [(start, 188), (start, 228), (finish, 347), (finish, 403)])
    for slot in SLOTS:
        x = 450 - slot
        draw.rectangle((x - 38, 151, x + 38, 170), fill=(160, 165, 148))
        disk(draw, (x, 188), 14, (33, 39, 40), outline=BRASS)
        disk(draw, (x, 403), 17, (33, 39, 40), outline=BRASS)
    return image


def deck(world: World) -> Image.Image:
    image = Image.new("RGB", SIZE, (215, 210, 197))
    draw = ImageDraw.Draw(image)
    draw.rounded_rectangle((74, 109, 826, 482), 20, fill=(185, 185, 166))
    for x in range(150, 802, 50):
        draw.line((x, 158, x, 460), fill=(169, 170, 151), width=2)
    for y in range(160, 461, 50):
        draw.line((110, y, 799, y), fill=(169, 170, 151), width=2)

    draw.rounded_rectangle((74, 70, 826, 153), 14, fill=FRAME)
    fasteners(draw, 104, reverse=True)
    for slot in SLOTS:
        disk(draw, (450 - slot, 137), 16, (33, 39, 40), outline=BRASS)
    for _, _, (x, y), colour in SOCKETS:
        centre = (450 - x, 137 + y)
        disk(draw, centre, 22, colour, outline=FRAME)
        disk(draw, centre, 7, (32, 34, 38))

    tip_start, y = 300, 423
    tip_end = tip_start + world.lead_length
    jacket(draw, [(tip_start, y), (tip_end, y)])
    for x in (tip_start, tip_end):
        disk(draw, (x, y), 12, (217, 186, 106), outline=FRAME)
        disk(draw, (x, y), 4, (39, 45, 48))
    return image


def write_packet(output: Path, world: World) -> dict[str, object]:
    output.mkdir(parents=True, exist_ok=False)
    images = []
    for view, render in enumerate((front, rear, deck), 1):
        path = output / f"{view:02d}.png"
        render(world).save(path)
        images.append({"path": path.name, "sha256": sha(path.read_bytes())})

    write_json(
        output / "item.json",
        {
            "question": QUESTION,
            "options": OPTIONS,
            "images": images,
            "answer_format": "multiple_select",
        },
    )
    distances = world.distances()
    answer = "".join(
        key for key, distance in distances.items() if distance <= world.lead_length
    )
    margin = min(abs(distance - world.lead_length) for distance in distances.values())
    return {
        "answer": answer,
        "image_hashes": [entry["sha256"] for entry in images],
        "socket_distances": distances,
        "limit": world.lead_length,
        "minimum_margin": margin,
    }


def build(output: Path) -> None:
    primary = World()
    variants = {
        "main": primary,
        "alternate-front": replace(primary, vents_horizontal=(False, True, True)),
        "alternate-harness": replace(primary, jack_for_bay=(0, 1, 2)),
        "alternate-lead": replace(primary, lead_length=255),
    }
    records = {
        name: write_packet(output / name, world) for name, world in variants.items()
    }

    baseline = records["main"]
    for view, (name, alternate) in enumerate(list(records.items())[1:], 1):
        assert alternate["answer"] != baseline["answer"], name
        original_hashes = baseline["image_hashes"]
        alternate_hashes = alternate["image_hashes"]
        changed = [
            index
            for index, (a, b) in enumerate(
                zip(original_hashes, alternate_hashes, strict=True), 1
            )
            if a != b
        ]
        assert changed == [view], name
        alternate["changed_image"] = view
    write_json(output / "geometry-check.private.json", records)


if __name__ == "__main__":
    build(Path(argv[1]))
