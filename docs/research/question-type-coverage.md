# Question type coverage at 180 items

The review assigns 14 final-question types and seven selected reasoning tags to the frozen 180-item cohort. Tags follow the stem and source-only solution. The same packet may appear in several groups. Difficulty uses the frozen structural-v2 tier. The two model columns count exact boxed verdicts only on matching packet and prompt receipts. Both models have 170 scored packets. [Tag rules](../benchmark/question-types.md) · [Case assignments](../../src/spatial_benchmark/dataset/question_types.json) · Per-type and intersection report (`work_dirs/runs/benchmark-180/type-review/coverage.json`)

## Question types

| Tag | Items | Easy / Medium / Hard | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | ---: | ---: | ---: | ---: |
| `projected_appearance` | 4 | 0 / 2 / 2 | 1/4 | 2/4 |
| `direction_angle` | 5 | 2 / 2 / 1 | 2/5 | 3/5 |
| `illumination` | 6 | 0 / 3 / 3 | 0/5 | 1/5 |
| `connectivity` | 7 | 2 / 1 / 4 | 1/6 | 3/6 |
| `fluid_extent` | 7 | 4 / 1 / 2 | 3/7 | 5/7 |
| `support_stability` | 7 | 1 / 5 / 1 | 1/7 | 4/7 |
| `event_timing` | 9 | 2 / 4 / 3 | 0/9 | 4/9 |
| `contact_collision` | 16 | 3 / 7 / 6 | 2/13 | 8/13 |
| `distance_length` | 19 | 7 / 8 / 4 | 6/18 | 14/18 |
| `position_alignment` | 20 | 5 / 10 / 5 | 7/20 | 13/20 |
| `route_reachability` | 20 | 7 / 6 / 7 | 4/19 | 11/19 |
| `visibility` | 21 | 3 / 9 / 9 | 3/21 | 11/21 |
| `coverage_overlap` | 24 | 7 / 9 / 8 | 8/23 | 14/23 |
| `fit_clearance` | 30 | 13 / 10 / 7 | 5/28 | 13/28 |

## Reasoning tags

| Tag | Items | Easy / Medium / Hard | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | ---: | ---: | ---: | ---: |
| `refraction` | 1 | 1 / 0 / 0 | 0/1 | 1/1 |
| `shadow_projection` | 6 | 1 / 2 / 3 | 0/5 | 2/5 |
| `interior_extremum` | 9 | 0 / 7 / 2 | 3/9 | 6/9 |
| `reflection` | 9 | 1 / 4 / 4 | 1/8 | 2/8 |
| `event_windows` | 11 | 1 / 6 / 4 | 1/11 | 4/11 |
| `coupled_motion` | 12 | 1 / 9 / 2 | 3/12 | 8/12 |
| `continuous_motion` | 40 | 8 / 20 / 12 | 5/37 | 22/37 |

## Undercovered challenge areas

- **Illumination** has six cases, three in the hard tier, and Sol scores 1/5. Both models miss the two scored hard cases, cast-shadow illumination items 070 and 095. This is the clearest small, low-accuracy slice. The unscored sixth packet stays outside the model denominators.
- **Visibility through reflection** has five cases, three hard, and both models score 1/5. The broader visibility family has 21 cases. Motion plus visibility has three cases, and Sol scores 1/3. These intersections identify useful expansion targets within an already common family.
- **Event timing** has nine cases, three hard. Qwen scores 0/9 and Sol scores 4/9. Sol scores 1/3 on hard items alone. The seven continuous event-window questions in this group account for three of the Sol successes. New questions can vary the event structure and the evidence that establishes the shared time frame.
- **Projected appearance** has four cases, two hard, with Sol at 2/4. The existing questions cover projected crossing, apparent width, angular separation and outline containment. More instances would make cross-mechanism comparisons possible.
- **Connectivity** has seven cases, four hard, with Sol at 3/6. Review separately across path topology, connected openings and cut edges. **Refraction** has one case and one Sol success. Its coverage is sparse and the available result gives little basis for ranking difficulty.

The full continuous-motion tag already spans 40 items, with Sol at 22/37. Its visibility and event-window intersections are more selective. These are descriptive results for overlapping and sometimes small groups. Source ambiguity, format errors, and the mixture of difficulty tiers can contribute to the observed spread.
