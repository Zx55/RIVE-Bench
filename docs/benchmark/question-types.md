# Question types and reasoning tags

The [question type catalog](../../src/spatial_benchmark/dataset/question_types.json) records the final geometric judgments in each frozen item. `question_type` is a nonempty list. `reasoning_tags` is a second, optional list of evidenced operations. The 240-item board is annotated from the public question and its shortest reviewed source-only geometry. Tags are private analysis metadata. They stay outside the images, public item manifest, model question, scoring key and structural difficulty score.

## Final judgments

| Tag | What the question asks |
| --- | --- |
| `visibility` | A line of sight, occlusion or the ability to see a target from a position. |
| `illumination` | Where light arrives or which region is in shadow. |
| `projected_appearance` | Apparent width, separation, crossing or containment in a view. |
| `position_alignment` | Which position, side, height or marked component matches a placement or alignment. |
| `direction_angle` | Heading, orientation, angle, motion direction or grade. |
| `distance_length` | A distance or length comparison, including a tether or cable budget. |
| `coverage_overlap` | Finite geometric containment, overlap, intersection or spatial coverage. |
| `fit_clearance` | Whether a finite object can fit, seat, engage or pass with clearance. |
| `contact_collision` | Which physical objects make contact or collide, including tests for their absence. |
| `route_reachability` | Which destinations can be reached along an admissible path. |
| `connectivity` | Component membership, network cuts, interlocking topology or continuity of a region. |
| `support_stability` | Physical supports, balance or equilibrium under the stated conditions. |
| `fluid_extent` | Fluid level, submersion, wet and dry extent, or liquid capacity. |
| `event_timing` | The order or simultaneity of events, or the number or extent of connected time or travel intervals. |

Choose tags that describe answer-bearing judgments. A fit result from two dimensions is still one fit predicate. Add a second tag when another necessary predicate distinguishes options, as when finding a feasible cart route also requires fitting the cart through its entrances. Use `route_reachability` for destination judgments and `connectivity` for component, link and cut judgments. Use `position_alignment` for a matching point or height and `coverage_overlap` for finite intersections or extents. Annotate a moving joint as a collision task when the options ask which parts it hits. Assign `event_timing` when the requested verdict includes event order, simultaneity, or a window condition such as visibility over more than half a walk.

## Reasoning tags

| Tag | Required operation |
| --- | --- |
| `reflection` | Bind or propagate an actual reflected path, including the modeled reflected sound path. |
| `shadow_projection` | Use a cast shadow to recover geometry or determine its true coverage. |
| `refraction` | Correct a light path across an optical interface. |
| `continuous_motion` | Check a finite motion or traversal interval for an answer-changing event or condition. |
| `interior_extremum` | Find an extremum inside the relevant interval. |
| `event_windows` | Find, order, intersect or join event times or intervals. |
| `coupled_motion` | Evaluate changing variables together under a common phase or a physical coupling. |

The last three are refinements of `continuous_motion`. A moving gear that only needs a final port alignment does not by itself require the continuous-motion tag. For example, 018 uses a mirror to recover a target before answering a direct visibility question. Its type is `visibility` and its reasoning tag is `reflection`. In 140 the final predicates are visibility and one uninterrupted window, with `continuous_motion` and `event_windows` as reasoning tags.

Add annotations after source-only review. Use the stable case ID and the SHA-256 of its reviewed public manifest. Recheck the tags when the final query or its necessary reasoning changes. A cohort report refuses an unannotated or mismatched packet. Overlapping categories share items, so retain separate per-tag counts and exact-score denominators.

```bash
python -m spatial_benchmark.dataset.question_types \
  work_dirs/runs/benchmark-240-refinement/240-v2-accuracy.json \
  work_dirs/runs/benchmark-240-refinement/240-type-coverage.json
```

[Baseline coverage and authoring priorities](../research/question-type-coverage.md) · [210-item expansion](../research/pilot-210.md) · [240-item expansion](../research/pilot-240.md)
