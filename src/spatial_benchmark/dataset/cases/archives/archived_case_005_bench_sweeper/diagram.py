"""Draw a private top-down guide, hidden scraper and receiving compartments."""

from pathlib import Path

from spatial_benchmark.dataset.authoring.spec import CaseDefinition, Record


def diagram(case: CaseDefinition, layout: Record, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    rows = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="910" height="590" viewBox="0 0 910 590">'
    ]
    rows.append('<rect width="910" height="590" fill="#eddfc7"/>')
    rows.append(
        f'<text x="55" y="45" font-family="sans-serif" font-size="26" fill="#33423e">{case.title} · private working plan</text>'
    )
    for label, (x0, x1, y0, y1) in layout["bin_mouths_mm"].items():
        rows.append(
            f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="#a4afb0" stroke="#465756" stroke-width="2"/>'
        )
        rows.append(
            f'<text x="{(x0 + x1) // 2}" y="{y1 - 22}" font-family="sans-serif" font-size="18" text-anchor="middle">{label}</text>'
        )
    low, high = layout["rail_ends_mm"]
    r = layout["rail_ordinate_mm"]
    rows.append(f'<path d="M{low} {r} H{high}" stroke="#33403d" stroke-width="26"/>')
    x0, x1 = layout["cover_x_mm"]
    y0, y1 = layout["cover_y_mm"]
    rows.append(
        f'<rect x="{x0}" y="{y0}" width="{x1 - x0}" height="{y1 - y0}" fill="none" stroke="#722e23" stroke-width="3" stroke-dasharray="5 4"/>'
    )
    w = layout["worlds"]["base"]
    x = w["working"]
    rows.append(
        f'<rect x="{x - 17}" y="{r - 18}" width="34" height="36" fill="#b8803d" rx="5"/>'
    )
    [left, y], [right, _] = w["geometry"]["blade_endpoints_mm"]
    mid = (left + right) // 2
    bend_y = layout["arm_bend_ordinate_mm"]
    rows.append(
        f'<path d="M{x} {r} V{bend_y} H{mid} V{y - 5}" fill="none" stroke="#5d5f5b" stroke-width="12"/>'
    )
    rows.append(
        f'<rect x="{left}" y="{y - 10}" width="{right - left}" height="10" fill="#824132"/>'
    )
    rows.append(
        f'<text x="{x0 + 16}" y="{y1 - 16}" font-family="sans-serif" font-size="17" fill="#623b31">Dashed line marks the opaque cover</text>'
    )
    rows.append("</svg>")
    (output / "private-plan.svg").write_text("\n".join(rows) + "\n")
