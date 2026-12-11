"""Draw the unhidden bows and return links for private source review."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record

from .geometry import OPTIONS, bow, mouth_points, order


def draw(_case: CaseDefinition, study: Record, root: Path) -> None:
    world = study["worlds"]["base"]
    img = Image.new("RGB", (1330, 1160), "#ece6d4")
    ink = ImageDraw.Draw(img)
    font = ImageFont.truetype("DejaVuSans-Bold.ttf", 30)
    tiny = ImageFont.truetype("DejaVuSans.ttf", 13)
    for i, k in enumerate(OPTIONS):
        x = 332 + (i % 2) * 665
        y = 290 + (i // 2) * 565

        def p(a: float, b: float) -> tuple[float, float]:
            return x + a * 0.94, y - b * 0.94

        ink.rectangle((*p(-312, 255), *p(312, -252)), fill="#d6d4b8", outline="#4d6860")
        ink.text(p(-292, 221), k, fill="#3e5b52", font=font)
        for xx, yy in world["post_centers_mm"].values():
            ink.ellipse((*p(xx - 28, yy + 28), *p(xx + 28, yy - 28)), fill="#62796a")
        for branch in world["ports"]:
            ink.line(
                [p(*t) for t in bow(world, branch, False)], fill="#977645", width=5
            )
        q = mouth_points(world)
        q[0], q[9] = (tuple(value[:2]) for value in world["guide_endpoints_mm"])
        for j, (a, b) in enumerate(order(world, k)):
            u, v = q[a]
            w, z = q[b]
            lane = -80 - 25 * j
            ink.line(
                [p(u, v), p(u, lane), p(w, lane), p(w, z)], fill="#21695b", width=4
            )
        for index, (u, v) in q.items():
            ink.text(p(u, v - 4), str(index), font=tiny, fill="#2a3933", anchor="mt")
    root.mkdir(parents=True, exist_ok=True)
    img.save(root / "world-review.png")
