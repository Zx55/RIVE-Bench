"""Author and release a benchmark case from a reviewed camera pool."""

import argparse
import json
from pathlib import Path

from spatial_benchmark.dataset.artifacts import read_json, write_json
from spatial_benchmark.dataset.authoring.pipeline import (
    build_text,
    render_stage,
    review_pool,
)
from spatial_benchmark.dataset.authoring.spec import RenderRequest
from spatial_benchmark.dataset.authoring.registry import (
    BATCH_CASES,
    CASES,
    STAGES,
    configuration,
)
from spatial_benchmark.dataset.packets.originals import VARIANTS, select_originals


def text_command(args: argparse.Namespace) -> None:
    names = (args.case,) if args.case else BATCH_CASES
    for name in names:
        build_text(CASES[name], args.output)


def render_command(args: argparse.Namespace) -> None:
    render_stage(
        CASES[args.case],
        RenderRequest(
            root=args.root.resolve(),
            stage=args.stage,
            assets=args.assets.resolve() if args.assets else None,
            samples=args.samples,
            extra_clutter=args.extra_clutter,
        ),
    )


def review_command(args: argparse.Namespace) -> None:
    root = args.root.resolve()
    names = (args.case,) if args.case else BATCH_CASES
    results = {}
    for name in names:
        result = review_pool(CASES[name], root, args.stage, args.observations)
        if result is not None:
            results[name] = result
    if results:
        print(json.dumps(results, indent=2))


def freeze_command(args: argparse.Namespace) -> None:
    args.output.parent.mkdir(parents=True, exist_ok=True)
    write_json(args.output, configuration(args.case))


def select_command(args: argparse.Namespace) -> None:
    select_originals(args.pool, read_json(args.views), args.output)


def verify_command(args: argparse.Namespace) -> None:
    from spatial_benchmark.verification.check import verify_run

    receipt = verify_run(args.config, args.source, args.lean, args.output)
    print(json.dumps(receipt["source_results"], indent=2))


def export_command(args: argparse.Namespace) -> None:
    from spatial_benchmark.dataset.packets.release import freeze_item

    freeze_item(
        args.run / "scene.json",
        args.run / "proofs/receipt.json",
        args.review,
        args.source,
        args.variant,
        args.output,
        release_pool=args.release_pool,
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    case_ids = tuple(CASES)

    text = commands.add_parser("text", help="Generate a private text prototype.")
    text.add_argument("output", type=Path)
    text.add_argument("--case", choices=case_ids)
    text.set_defaults(handler=text_command)

    render = commands.add_parser("render", help="Render a visual stage with Blender.")
    render.add_argument("root", type=Path)
    render.add_argument("stage", choices=STAGES)
    render.add_argument("case", choices=case_ids)
    render.add_argument("--assets", type=Path)
    render.add_argument("--samples", type=int)
    render.add_argument("--extra-clutter", action="store_true")
    render.set_defaults(handler=render_command)

    review = commands.add_parser("review", help="Audit a rendered camera pool.")
    review.add_argument("root", type=Path)
    review.add_argument("stage", choices=STAGES)
    review.add_argument("--case", choices=case_ids)
    review.add_argument("--observations", type=Path)
    review.set_defaults(handler=review_command)

    freeze = commands.add_parser("freeze", help="Export a private case configuration.")
    freeze.add_argument("case", choices=case_ids)
    freeze.add_argument("output", type=Path)
    freeze.set_defaults(handler=freeze_command)

    select = commands.add_parser(
        "select", help="Select original view IDs for a private candidate."
    )
    select.add_argument("pool", type=Path)
    select.add_argument(
        "views", type=Path, help="JSON mapping each variant to its ordered view IDs"
    )
    select.add_argument("output", type=Path)
    select.set_defaults(handler=select_command)

    verify = commands.add_parser(
        "verify", help="Freeze and check a selected packet with Lean."
    )
    verify.add_argument("config", type=Path)
    verify.add_argument("source", type=Path)
    verify.add_argument("output", type=Path)
    verify.add_argument("--lean", type=Path, required=True)
    verify.set_defaults(handler=verify_command)

    export = commands.add_parser(
        "export", help="Export one verified and reviewed public item."
    )
    export.add_argument("run", type=Path, help="Output directory from verify")
    export.add_argument("source", type=Path)
    export.add_argument("review", type=Path)
    export.add_argument("variant", choices=VARIANTS)
    export.add_argument("output", type=Path)
    export.add_argument(
        "--release-pool",
        type=Path,
        help="Reviewed pool for optional supplementary views",
    )
    export.set_defaults(handler=export_command)

    args = parser.parse_args()
    try:
        args.handler(args)
    except (ValueError, FileExistsError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
