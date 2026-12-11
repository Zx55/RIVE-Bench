# Forty-item difficulty expansion

This wave adds public items 131–170 to the source-revised 130-item board. Three parallel author groups worked on ray and volume geometry, mechanical fixtures, and connections through service spaces. The older 130 items retain their released inputs and are used for structural ranking. Only the 40 additions receive fresh model requests.

## Source review and Lean verification

Each new case went through an idea review, text and visual prototypes, dressed Blender capture, and exact-image review before evaluation. Review covered the binding of annotated ports and axes, the clarity of real contact and clearances, and whether a supplementary image accidentally exposes the decisive evidence. The authoring records retain controlled scene variants privately. Four primary and four control option verdicts were checked in Lean for every case. An independent replay reproduced the proof receipt and exported exactly the same PNG bytes and question manifest.

Examples of pre-freeze corrections include tracing both legs in the ribbon reflection, registering the underside instead of the centerline for overhead cord clearance, showing physical openings in a corridor whose rendered walls had blocked the intended route, and cropping away an answer-bearing overview of the roof stairs. The wash-tank and removable-board prototypes were redesigned to test different geometric decisions from superficially similar retained cases.

Every released packet includes unrelated scene props and at least one supplementary observation. The rendered surveys use visible calibration marks to keep geometric differences reproducible. Many fixture observations are stylized orthographic surveys, which limits what this wave establishes about performance on photographs. The Lean source theorem is conditional on the declared observation model and the reviewed visual correspondences. In 145 and 148, assuming the answer set is nonempty gives an option-elimination route without one geometric confirmation view. In 154, the shared hinge frame supplies registration but its omission has no independently established nonempty alternative answer. These items remain source-sufficient and the structured view counts should be read as reviewed evidence counts. Admission protocol (`work_dirs/runs/benchmark-170/admission.md`) · Prototype decisions (`work_dirs/runs/benchmark-170/prototype-review.md`) · Selected audit notes (`work_dirs/runs/benchmark-170/final-review.md`)

## Difficulty and evaluation

The 170-item board is ranked together by structural-v1 before scoring, with 51 easy, 68 medium, and 51 hard items. Scores track relevant bindings, dependency depth, joins and query type. Supplemental images do not add points to the structural score. The empirical easy, medium and hard Sol reference rates are 80%, 60% and 40%.

The two direct conditions receive exactly the same ordered original images, question, four choices and final boxed-answer instructions. Qwen3.8-27B uses thinking and a 32,768-token context per request. GPT-5.6 Sol uses medium reasoning effort on the Responses API. Neither condition has tools. Early submissions use reviewed immutable packets and are joined by exact content and settings receipts. The incoming run log exposed a few early selections before the final rank file was written. They did not trigger any changes to the released packets or the existing rank formula.

The 40 packets contain 181 distinct PNGs, with 141 reviewed core images and 40 supplementary images. Packets contain three to six images. The median item question has 30.5 words before the answer-format suffix. The authors targeted hard designs on 34 items. Ranking the full board yields 6 easy, 10 medium, and 24 hard items in the new slice. The hard keys have one, two, and three correct choices on 7, 12, and 5 items respectively. Independent proof replay checked 580 declarations across source, option, and control results. Native rerendering reproduced RGB exactly for all 10 frames of item 158 and all 12 frames of the earlier retention-walk survey.

| Structural tier | Qwen3.8-27B | GPT-5.6 Sol Medium |
| --- | ---: | ---: |
| Easy | 2/6 (33.3%) | 3/6 (50.0%) |
| Medium | 2/10 (20.0%) | 3/10 (30.0%) |
| Hard | 7/24 (29.2%) | 13/24 (54.2%) |
| **New items** | **11/40 (27.5%)** | **19/40 (47.5%)** |

All 80 responses completed with a parseable boxed answer. Both models solved 7 items, Qwen alone solved 4, Sol alone solved 12, and both missed 17. Median request time was 615 seconds for Qwen and 49 seconds for Sol. These measurements describe the 40 new items and their ranks in the 170-item board. Frozen board (`work_dirs/runs/benchmark-170/candidate-board.json`) · Structural ranks (`work_dirs/runs/benchmark-170/ranked.json`) · Prediction lock (`work_dirs/runs/benchmark-170/boxed-131-170/prediction-lock.json`) · Scores (`work_dirs/runs/benchmark-170/boxed-131-170/scores.json`) · Paired items (`work_dirs/runs/benchmark-170/boxed-131-170/paired.tsv`)

## Calibration and error review

Sol's hard accuracy of 54.2% exceeds the 40% reference. Its medium accuracy is lower than its hard accuracy. Sol solved 8/14 ray and volume items, 5/13 mechanical fixture items, and 6/13 service-space items. Qwen solved 4/14, 4/13, and 3/13 in the same groups. All six easy items come from the fixture group, so the tier comparison also reflects the mixture of mechanisms. Fixture profiles can put coupled mechanical steps into one graph node. For example, item 147 combines two signed gear ratios in one step and receives a structural score that places it in the easy group.

On 133 Qwen underestimated the rotating crate's maximum eastward reach before the stop and incorrectly admitted B. On 145 Qwen used the similarity of socket and pin colors as a mating cue, while Sol's extra A is the option that matches the plan but fails the depth check. On 160 Qwen imagined a route across the green model backing beyond the walkable corridors. Distinguishing the backing from the corridor floor more explicitly would remove that visual interpretation. The 167 tread revision gave each disqualified candidate a different visible reason to fail. Sol still selected the extra route A, whose direction and door state were both valid but whose tread was different. Sol returns boxed choices in this run. Its exact failure process cannot be determined from a selection alone. [Crate sweep](../../src/spatial_benchmark/dataset/cases/case_104_crate_corner_turn/solution.md) · [Cradle alignment](../../src/spatial_benchmark/dataset/cases/case_113_offset_cradle_turnover/solution.md) · [Corridor cut](../../src/spatial_benchmark/dataset/cases/case_117_two_sided_loading_cut/solution.md) · [Footprint trails](../../src/spatial_benchmark/dataset/cases/case_122_footprints_washed_thresholds/solution.md)

## Targeted source and shortcut revisions

The revised board replaces seven packets while preserving their public IDs. Item 147 uses a shared eight-spoke angular index for the handle, guard and fixed ports. Each of the two external mesh ratios can change the answer independently. Item 160 removes the backing surface and restricts travel to the raised platforms, corridors and doorways. Item 145 gives the initial elevation an answer-changing alternative. Item 148 does the same for the across-stop. Item 152 places a candidate inside the axis-aligned rectangle and outside the real support polygon. Item 157 distinguishes two jaws at the same height by making clear width decisive. Item 165 shows a bin through a centered opening that is too narrow for the puck.

The seven revised packets were reviewed from their final Blender RGB images. The four option theorems for each primary packet and private control were replayed independently in Lean. For 145 and 148, the answer-changing control alters the geometry depicted in image 2. The other views have the same visible cues and less than 0.001 mean absolute difference per RGB channel on the 0–255 scale. For 165, propagating ±4 px point-selection errors through the rim and datum endpoints gives a puck radius interval of 24.54–39.20 cm and a C-aperture half-width interval of 9.20–23.61 cm. The two intervals are disjoint. Seven-packet board (`work_dirs/runs/benchmark-170/targeted-revision/board.json`) · Revised 170-item board (`work_dirs/runs/benchmark-170/targeted-revision/candidate-board.json`)

An offline ablation of 154 removed image 3, the hinge installation view. Images 1 and 2 show the vertical blue hinge edge and horizontal ochre hinge edge. Image 4 identifies the lettered openings. Lean enumerates the four axis combinations with the other observed data fixed. The only nonempty result is AC for the primary scene and AD for the control. Exchanging the locations of C and D in the fixed opening chart gives an alternate answer when image 4 is absent. The existing 154 release and model requests were preserved. Retained views (`work_dirs/runs/benchmark-170/targeted-revision/154/retained.jpg`) · Omission proof (`work_dirs/runs/benchmark-170/targeted-revision/154/FrameOmission.lean`)

A 12-item structural trial used the unnormalized score (20D + 15A + 15J + 10Q + 5L + 3V). Annotations used the shortest defensible geometry from the reviewed images and were made without using the new selections to fit the weights. Both rubrics ranked the same 12 current packets into three groups of four. Items 145 and 147 moved from medium to hard. Item 146 moved from easy to medium, item 165 from hard to medium, and item 133 from hard to easy. The last movement exposes a limitation of treating a continuous sweep with an interior extremum as a single final-query category. The sample is purposive and has one annotator. The official board continues to use its frozen structural-v1 ranks. Trial annotations and scores (`work_dirs/runs/benchmark-170/targeted-revision/difficulty-trial.md`)

Using the matching current-packet Sol results in this sample, v1 gives 3/4, 2/4 and 3/4 correct across easy, medium and hard. V2 gives 3/4, 1/4 and 4/4. The trial still shows a medium–hard inversion. A subsequent calibration needs a mechanism-balanced sample and a separate test for whether the final geometric judgment requires a continuous optimization, such as an interior sweep extremum.

### Seven-item retest

The seven archived ancestors and seven amended items use the same model settings, 32,768-token Qwen context, tool-free inputs and boxed exact-set scoring. Each Qwen worker handled one request at a time in the retest. Both models returned seven parseable boxes. Qwen moved from 3/7 to 1/7, gaining 147 and losing 152, 157 and 165. Sol moved from 3/7 to 5/7, gaining 145 and 147. These single trials compare targeted revisions and carry run-to-run variation.

| Item | Old → revised key | Qwen old → revised | Sol old → revised |
| --- | --- | --- | --- |
| 145 | C → C | BC → AD | AC → C |
| 147 | BD → BD | ABC → BD | D → BD |
| 148 | A → A | ABC → ABC | D → D |
| 152 | BD → BD | BD → AB | ABD → ABCD |
| 157 | B → D | B → AD | B → D |
| 160 | ACD → ACD | D → D | ACD → ACD |
| 165 | AD → AD | AD → ACD | AD → AD |

Qwen's 147 answer tracks both meshes and converts the rotation to the far-end view. On 148 it treated the two hooks as stacked at a common hole. On 152 it described three contacts, although both plates show two feet. On 157 it used the width to reject B, then admitted A by checking its center height without applying the jaw's vertical envelope. On 160 it invented an open bypass between segmented corridor runs despite the explicit travel domain. On 165 it followed the visible center ray through C to the bin and skipped the finite puck footprint. Sol's returned boxes leave its intermediate reasons unobserved. Prediction lock (`work_dirs/runs/benchmark-170/targeted-revision/boxed/prediction-lock.json`) · Old/new comparison (`work_dirs/runs/benchmark-170/targeted-revision/comparison.json`)

Replacing the seven older results with these matching new receipts leaves 160 of 170 current packets with comparable predictions. Under the original frozen tiers, Qwen has 18/45 easy, 10/67 medium and 12/48 hard, totaling 40/160. Sol has 37/45 easy, 31/67 medium and 24/48 hard, totaling 92/160. The remaining ten current packets still await exact-version evaluation. This rollup combines existing receipts.
