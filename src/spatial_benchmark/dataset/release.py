"""Package a reviewed original packet using the standalone export command."""

import argparse
from pathlib import Path

from spatial_benchmark.dataset.packets.originals import VARIANTS
from spatial_benchmark.dataset.packets.release import freeze_item


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path)
    parser.add_argument("receipt", type=Path)
    parser.add_argument("review", type=Path)
    parser.add_argument("source", type=Path)
    parser.add_argument("variant", choices=VARIANTS)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    freeze_item(
        args.scene,
        args.receipt,
        args.review,
        args.source,
        args.variant,
        args.output,
    )


if __name__ == "__main__":
    main()
