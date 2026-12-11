"""Compare matched raw images for clues that survived an omitted observation."""

import numpy as np


def summarize_difference(
    reference: np.ndarray, alternate: np.ndarray
) -> dict[str, object]:
    difference = alternate.astype(np.int16) - reference.astype(np.int16)
    absolute = np.abs(difference)
    scalar = absolute.max(axis=-1)
    windows = 11
    sums = np.pad(scalar.astype(np.int64), ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    local = (
        sums[windows:, windows:]
        - sums[windows:, :-windows]
        - sums[:-windows, windows:]
        + sums[:-windows, :-windows]
    ) / windows**2
    hue_shift = difference.max(axis=-1) - difference.min(axis=-1)
    y, x = np.unravel_index(np.argmax(local), local.shape)
    return {
        "max_rgb_channel_delta": int(absolute.max()),
        "mean_rgb_channel_delta": round(float(absolute.mean()), 8),
        "pixels_over_ten_levels": int(np.count_nonzero(scalar > 10)),
        "pixels_with_chromatic_delta_over_ten_levels": int(
            np.count_nonzero(hue_shift > 10)
        ),
        "max_local_mean_abs_value_11px": round(float(local.max()), 6),
        "max_local_window_top_left_xy": [int(x), int(y)],
    }


def check_difference(metrics: dict[str, object], removed: bool) -> None:
    if removed:
        if metrics["pixels_over_ten_levels"] < 1000:
            raise ValueError(
                "The removed source role must display a real visible change between the two worlds."
            )
    elif (
        metrics["max_rgb_channel_delta"] > 2
        or metrics["mean_rgb_channel_delta"] > 0.002
        or metrics["max_local_mean_abs_value_11px"] > 0.35
        or metrics["pixels_with_chromatic_delta_over_ten_levels"]
    ):
        raise ValueError(
            "A retained photograph still shows an answer-changing feature, color or shadow."
        )
