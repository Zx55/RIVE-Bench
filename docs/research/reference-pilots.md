# Reference pilots for difficulty and source verification

Cases 001 and 002 anchor easy and medium item authoring. [Case 004](service-corridor-proposal.md) anchors hard route clearance. All three use the frozen originals, four options, and the shared boxed scoring run described in the [45-item evaluation](pilot-100.md#final-boxed-answer-evaluation-for-the-45-item-checkpoint).

| Reference | Difficulty anchor | Minimal original images | Checked answer |
| --- | --- | ---: | --- |
| 001 · Workbench clearance | Easy | 2 | A |
| 002 · Entryway mirror visibility | Medium | 3 | A |

Each case has a checked certificate for A and checked exclusions for B, C, and D. Lean 4.19.0 checked the frozen scenes with `--trust=0`. The scene JSON binds the source observations to the original image hashes. Source conclusions are conditional on the recorded correspondences and uncertainty bounds. [Verification design](../architecture/formal-verification.md) · [Artifacts](../usage/README.md#retained-benchmark-artifacts)

## Workbench clearance

The oriented bin and usable bay are compared in square-floor-tile units. The two originals support bounds on bin width, depth and height, plus the available dimensions after accounting for the stop and front overhang. Lean checks the three strict clearance inequalities. Increasing the depth uncertainty enough to overlap the intervals would leave that dimension unresolved. An answer-changing development control separated the depth intervals at ±2 px and overlapped at ±3 px, which illustrates how camera choice affects the strength of the source conclusion.

The 100-item refinement of public item 040 uses a three-image packet. The side photo shows the bin and usable bay at one scale, and the two other images support their widths. The two-image result above describes the original reference evaluation. [Revised workbench review](../../src/spatial_benchmark/dataset/cases/case_039_workbench_fit/prototype/review.md)

## Entryway camera and route certificates

The observer stands above the center of the striped mat in Image 2, with an eye height of 1.56 m above the tiled floor. The mirror locates the hidden umbrella, the landing registers the mat and doorway, and the side view shows the open leaf, bench, tall cabinet and last stretch of the sightline. The side camera excludes the umbrella from both direct and reflected sight.

The shared bench marks and tile grid register the mirror and corridor views. Measured intervals bound the mat center, the reflected target sample, and the opening up to about 1.99 m above the floor. Lean propagates endpoint uncertainty through five consecutive clear volumes and separately checks the mirror bounce and both unoccluded segments. Reducing the measured doorway clearance or inserting a blocker in the terminal volume fails the corresponding obligation.

The selected triple is the smallest validated packet in the five-camera pool. Dropping the mirror loses the target location. Dropping the landing leaves the doorway chart underconstrained. Dropping the side view allows a blocker in the terminal volume. The narrower-packet controls are scoped to the reviewed observation model and the documented photometric tolerances.
