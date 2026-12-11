# 275 · Service-yard safety shutter

A trolley crosses the shutter from its nose to its tail at a constant speed. Its drive and the shutter timer share the same start signal. Which run passes completely while the shutter is above the trolley? Choose one.

- **A.** Run A
- **B.** Run B
- **C.** Run C
- **D.** Run D

## Hidden state and geometric verdict

A fitted replaceable cam holds the gate high for one interval. The alternate fitting shifts that interval without changing trolley speed, length, or the four externally selectable run starts.

Bind the photographed cam tracks to the opening threshold measured on the shutter. Map the four clips to the nose crossing in the same timing frame. Extend each by trolley length divided by speed and test containment in the high interval.

The time margin in seconds is min(nose − open, close − tail). With ±0.15 s per cam event, ±0.15 s per nose and ±0.20 s for transit, the smallest necessary rejection remains at least 0.30 s. Treat the skid as completely occupying the threshold plane between crossings. Positive entries are true. Negative entries explicitly reject the option under the same predicate.

| World | A | B | C | D | Key |
| --- | ---: | ---: | ---: | ---: | ---: |
| base | -2.000 | +1.200 | -0.800 | -3.200 | B |
| cam_reindexed | -4.000 | -0.800 | +1.200 | -1.200 | C |

Shortcut witness. Nose-only checks make C look acceptable in the public world at 10.8 s, even though the tail leaves at 12.8 s. The shifted actual cam makes C safe and B early.

## Original photographs

1. **Trolley aligned at the gate** (core). One measured physical wheelbase and body silhouette establish the nose–tail passage duration. Speed shown by the drive plate.
2. **Opened housing and installed cam** (core). The actual keyed cam shoulder and two indexed transition marks, with the shutter high position and start datum.
3. **Bay approach context** (distractor). Idle open spare loading door and common caster design, with no visible event chart for the tested gate.
4. **Run control console** (core). One marked clock ring supports the four nose crossing times; the synchronizing datum is shared with the fitted cam.

The image studies and verdict table use the same geometry. They show which features each composition must preserve. The diagrams and verdict coordinates remain private. The listed source cameras are the proposed sufficient subset. Camera and uncertainty claims await native production and blind review.
