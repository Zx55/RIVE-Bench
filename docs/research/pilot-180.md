# Continuous-motion expansion

The 180-item board adds ten questions on continuous spatial judgments and revises items 133 and 140. Three author groups independently produced text and visual prototypes. Review checked whether changing the recovered motion or ignoring a critical part of it changes an allowed answer. After the prototype gate, the authors built dressed Blender scenes and independent primary and control observations. The final public inputs use the existing tool-free boxed protocol.

## Authoring and verification

The two revised and ten new packets contain 38 reviewed sufficient images and 12 supplementary images. Each supplementary image shows nearby or spare equipment or a competing fixture with a visible difference. The authors supplied a registered start and stop, a guide, a coupling, or an equivalent visible constraint for every motion. The public packet does not provide a swept trace or a private view of the decisive pose. Several mechanical observations are stylized survey exhibits, which limits conclusions about natural photographs.

| Item | Spatial judgment | What can break a shortcut |
| --- | --- | --- |
| 133 | Crate clearance through the installed quarter-turn | The fitted drive determines which signed quarter is available. Both end poses at B clear, and an interior pose contacts the bench. |
| 140 | Exactly one connected visible interval along a bent walk | A and B share visible endpoints. A's intervals connect across the bend, and B's are separated. D reveals the target only in the interior. |
| 171 | Crossings made by a keyed drafting trammel | Shoe identity and stylus offset determine the ellipse and its intersections with finite witness strips. |
| 172 | Minimum spacing of two simultaneously moving heads | The drive side sets the follower's signed direction. The closest relative position can be between both endpoint poses. |
| 173 | Swept coverage of a taut guide cord | The visible return and spring reel impose different constraints. A point can be crossed twice inside the stroke. |
| 174 | Mirror visibility throughout a walk | Finite mirror extent and an intermediate blocker remove different parts of the viewing rail. |
| 175 | First red and blue reed contact around a swing | A shorter early reed can miss the peg. The remaining events have to be ordered across the angular zero. |
| 176 | Clearance through collars during a guided twist and lift | The follower groove changes phase between matching entry and exit headings, and the key has finite width. |
| 177 | Trip order and deadline for linked moving carriers | The installed rack and pinion ratio sets the event order, and the amber carriage stop limits both events. |
| 178 | Simultaneous visibility of two sliding tips | Distinct depths make the two slit plane intervals move at different rates. Individual visibility does not establish overlap. |
| 179 | Elevated station crossings of a rack-driven bracket | The fixed rack couples translation and rotation. The bracket passes above the gauge between low endpoint poses. |
| 180 | Maximum hose span over a physically bounded arm sweep | One hook is safe at both ends and fails inside. Another passes the actual quarter sweep and fails a full circle test. |

All 12 exact public RGB packets and their manifest hashes passed parent review. Each scene and its answer-changing control has four Lean option verdicts. Independent replay reproduces the receipts and public packet bytes. The proofs check the exact finite comparisons derived from each continuous model. Their geometry reductions use the relevant full interval, for example a quadratic extremum, a monotonicity partition, or intersection of affine event windows. Image readability and the validity of those reductions are separate review obligations. The ten additions have three singleton, four double and three triple keys. Approved source images and proofs (`work_dirs/runs/benchmark-180/admission.json`) · Frozen board (`work_dirs/runs/benchmark-180/candidate-board.json`)

## Difficulty migration

The structural-v2 scorer uses the raw score (20D + 15A + 15J + 10Q + 5L + 3V). An explicit level-3 judgment requires an answer-changing critical event, interior extremum, or interval relationship. A simple complete envelope is level 2. Final-query calculations can be separated from the hidden-state depth. Reclassification uses the frozen profiles independently of model outputs.

The full board has 54 easy, 72 medium and 54 hard items. The revised 133 and 140 remain hard, and three of the ten new items are hard. Seven new items are medium. A full-motion query contributes to Q while depth, independent evidence, and the necessary layout and images still contribute separately. Thirty-seven profiles carry reviewed explicit final judgments. The remaining 143 use the bounded legacy level. Thirty-four profiles were rebound after verifying that their original image order, hashes, format and options match the earlier wording checkpoint. The release packets themselves were preserved during regrading. [Rubric](../benchmark/README.md#difficulty-scores-and-tiers) · Ranked 170 items (`work_dirs/runs/benchmark-180/170-ranked.json`) · Ranked 180 items (`work_dirs/runs/benchmark-180/180-ranked.json`)

## Evaluation

The two direct conditions receive the frozen RGB packets, four options and boxed final-answer instruction. Qwen3.8-27B uses thinking with the same 32,768-token context and decoding settings as the prior wave. GPT-5.6 Sol uses medium reasoning effort. The 12 changed or new packets are the only fresh requests.

### Ten new items

| Item | Structural tier | Checked key | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | --- | --- | --- | --- |
| 171 | Medium | BC | BC | BC |
| 172 | Medium | BCD | ACD | BCD |
| 173 | Medium | A | A | A |
| 174 | Hard | A | ABC | No accepted box |
| 175 | Hard | ACD | CD | CD |
| 176 | Hard | AC | C | AC |
| 177 | Medium | AD | A | AD |
| 178 | Medium | AC | ACD | No accepted box |
| 179 | Medium | BCD | CD | AB |
| 180 | Medium | C | AC | C |

Qwen solved 2/10 and Sol solved 6/10. On the three hard items Qwen scored 0/3 and Sol scored 1/3. On the seven medium items they scored 2/7 and 5/7. The two Sol format failures are substantive misses as well. Its written answer on 174 was the empty set, and on 178 it reported C without A.

Both models missed the early reachable red reed on 175. Qwen read the horizontally displaced ranges on 174 as walks at different x coordinates despite the shared rail cue. Its 172 answer compared the spacing at a guessed moment instead of minimizing relative separation over the synchronized stroke. It evaluated 180 at the two stop poses and admitted A, which fails in the interior. These examples include evidence binding, signed event order, and genuine continuous optimization errors. Exact prediction lock (`work_dirs/runs/benchmark-180/boxed/prediction-lock.json`)

### Revised items

| Item | Checked key | Qwen old → revised | Sol old → revised |
| --- | --- | --- | --- |
| 133 | AC | ABC → CD | ABC → AC |
| 140 | AD | AD → CD | AD → AD |

On 133, Sol compared the maximum support over the entire available quarter at each station. Qwen recovered the correct counterclockwise turn and then used a front-facing shortcut, omitting the station clearances and treating a rear diagonal as safe. On 140, Sol identified the number of connected windows. Qwen treated all first legs as occluded and used incorrect positions for two second legs. Across the 12 fresh packets, Qwen scored 2/12 and Sol scored 8/12. Paired retest (`work_dirs/runs/benchmark-180/paired-retest.json`)

### Exact-version cohort accuracy

The rollup matches case ID, public manifest digest, prompt digest, checked answer and model configuration. The earlier 170-item archive and the expanded 180-item board each lack ten current-version receipts. The remaining denominators include all completed attempts, including the two new Sol format errors.

| Board and rubric | Tier | Tier size | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | --- | ---: | ---: | ---: |
| Revised 170, v1 on same packets | Easy | 51 | 18/45 (40.0%) | 35/45 (77.8%) |
| Revised 170, v1 on same packets | Medium | 68 | 10/67 (14.9%) | 33/67 (49.3%) |
| Revised 170, v1 on same packets | Hard | 51 | 11/48 (22.9%) | 25/48 (52.1%) |
| Revised 170, v2 | Easy | 51 | 16/46 (34.8%) | 34/46 (73.9%) |
| Revised 170, v2 | Medium | 68 | 13/66 (19.7%) | 34/66 (51.5%) |
| Revised 170, v2 | Hard | 51 | 10/48 (20.8%) | 25/48 (52.1%) |
| Expanded 180, v2 | Easy | 54 | 18/49 (36.7%) | 35/49 (71.4%) |
| Expanded 180, v2 | Medium | 72 | 13/70 (18.6%) | 38/70 (54.3%) |
| Expanded 180, v2 | Hard | 54 | 10/51 (19.6%) | 26/51 (51.0%) |

On the same 170 packets, 35 cases change tier under v2. Sol's hard score exceeds its medium score by 0.6 points, compared with 2.8 points under v1. V2 lowers the measured easy accuracy on that matched comparison. On the 180-item board, Sol has a descending accuracy gradient, while Qwen's hard accuracy is still slightly higher than its medium accuracy. The 180-item board totals are 41/170 (24.1%) for Qwen and 99/170 (58.2%) for Sol. The results provide an external calibration check for the structural score. Exact 170 rollup (`work_dirs/runs/benchmark-180/170-v2-accuracy.json`) · Exact 180 rollup (`work_dirs/runs/benchmark-180/180-v2-accuracy.json`)
