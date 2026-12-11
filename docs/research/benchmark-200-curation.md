# Curation from 300 to 200 items

The 200-item evaluation board retains all 72 cases with completed Cursor DeepSeek V4.1 Flash 1017 High turns, including three answer-format errors. It retains another 128 cases and moves 100 to standby packages under `cases/archives/`. The new public sequence is 001–200 in the order of the repaired 300-item snapshot. The item manifests, ordered RGB originals, and proof receipt bytes carry forward. The examples and standby IDs on this page use the prior public numbering. Final release board (`work_dirs/runs/final-200/board.json`) · Repaired 300-item snapshot (`work_dirs/runs/final-300/board.json`)

## Selection

Three reviewers assessed the 228 eligible items by first recording the shortest source-supported solution, plausible shortcuts, and related mechanisms. The review reused the previous RGB and Lean audit when its manifest matched and checked the current materials for the 25 revised packets. Targeted follow-up inspected frozen originals and the saved direct baselines. The curator reviewed borderline cases across partitions and gave priority to short or redundant reasoning paths. Correctness on GPT-5.6 Sol Medium and Qwen3.8-27B resolved cases with comparable source complexity. The legacy structural tier supplied a secondary tie-break. Full decision ledger (`work_dirs/runs/benchmark-200-curation/selection.json`) · Standby rationales (`work_dirs/runs/benchmark-200-curation/standby-review.md`) · Adjudications (`work_dirs/runs/benchmark-200-curation/adjudication.json`)

Case 142 moves to standby because the uniquely smallest outline gives the right answer without recovering the fitted eye and aperture. Case 190 moves to standby because the two physically longest bars are also the correct two after projection and clipping. Case 221 moves to standby because the image uses a shared ruler for an input-travel mark without clearly distinguishing the ruler datum from the travel origin. Both models took the alternative reading. Cases 171, 194, and 234 stay, even though both models answered them correctly. Their source arguments still need a continuous ellipse, simultaneous portal constraints, and separate route-clearance and timing checks, respectively.

The 200-item board preserves every one of the 14 question types, all seven reasoning tags, and 49 of the 50 observed question-type and reasoning-tag combinations. The missing joint tag is projected appearance with reflection, which had only case 190. Finite reflection and clipped apparent width remain individually represented, including cases 192 and 254. Continuous motion appears in 59 items, refraction in three, and fluid extent in seven. The joint optical tag is a candidate for a future item that makes raw and reflected width produce different choices. Coverage and counts (`work_dirs/runs/benchmark-200-curation/summary.json`)

## Retrospective comparison

| Board | Easy / medium / hard on the inherited ranking | GPT-5.6 Sol Medium | Qwen3.8-27B |
| --- | ---: | ---: | ---: |
| Repaired 300 | 90 / 120 / 90 | 174/300 (58.0%) | 70/300 (23.3%) |
| Retained 200 | 38 / 75 / 87 | 106/200 (53.0%) | 28/200 (14.0%) |
| Standby 100 | 52 / 45 / 3 | 68/100 (68.0%) | 42/100 (42.0%) |

The two direct scores were used during selection. Their retrospective changes measure the composition of the new board. An independent model run can measure generalization to additional systems. The ranking labels are inherited for comparison, including those of revised packets. The 200-item board remains fixed at these IDs for subsequent evaluations.

The existing evaluation preparation command accepted both curation boards, including 994 retained and 412 standby originals. After renumbering, preparation also accepted the final 200-item board. Each item matches its frozen manifest and the copied proof receipt. Reindexed direct and Cursor results point to the original response records. Release integrity (`work_dirs/runs/final-200/integrity.json`) · Direct results (`work_dirs/runs/final-200/direct-scores.json`) · Cursor history (`work_dirs/runs/final-200/cursor-deepseek-history.json`)

## Intended difficulty and observed outcomes

The retained cases carry their original board-level authoring targets. These describe the intended evidence and geometric demands. The structural 60/80/60 split is a separate analysis. In that split Sol scores 46/60, 34/80, and 26/60, so the middle and hard groups are close. A targeted review found four profiles that counted part of the final judgment twice. It also found shorter tasks where an overlooked view or finite geometric check changes the key. [Design criteria](../benchmark/README.md#intended-and-observed-difficulty) · Structural split (`work_dirs/runs/benchmark-200-curation/retained-200-tier-accuracy.json`) · 72-item trace audit (`work_dirs/runs/benchmark-200-curation/tier-audit-72.md`)

| Intended tier | Items | GPT-5.6 Sol Medium | Qwen3.8-27B |
| --- | ---: | ---: | ---: |
| Easy | 31 | 28/31 (90.3%) | 4/31 (12.9%) |
| Medium | 60 | 30/60 (50.0%) | 7/60 (11.7%) |
| Hard | 109 | 48/109 (44.0%) | 17/109 (15.6%) |

Across the two direct baselines, 17 items are correct for both, 88 are correct for Sol only, 11 are correct for Qwen only, and 80 are wrong for both. The four remaining items have incomplete Qwen responses. Cursor DeepSeek answers 6 of the 27 double-miss items for which it has a completed turn. These outcome groups describe the measured systems on this cohort. They depend on the model pool, evaluation setup, and the use of the direct results during curation. Exact-manifest outcomes (`work_dirs/runs/benchmark-200-curation/retained-200-design-and-outcomes.json`)

## Harness evaluation on the final 200 items

The six primary systems use the same frozen inputs, exact-set boxed scoring, and intended authoring tiers. Qwen3.8-27B used a 30-minute exploration window per item. The other five systems used 15 minutes. Each system had access to offline Python, VGGT, and SAM 2 and used an answer-only message in the same session if exploration expired. Format and terminal request errors count in the accuracy denominators. [Harness protocol](../benchmark/harness-evaluation.md) · Frozen board (`work_dirs/runs/final-200/board.json`)

For the five primary OpenCode configurations, we compute the median long-stream rate from saved assistant-message receipts. We divide reported generated tokens (output plus separately reported reasoning) by the time from `firstToken` to `streamed`, deduplicate message IDs across exploration and final-answer histories, and require at least 1,000 generated tokens with both timestamps present. Median rates are 45.3 tokens/s for Qwen (1,667 streams), 37.1 for Gemma (626), 40.4 for Seed (1,499), 53.7 for GLM (1,631), and 93.1 for DeepSeek (2,811). Codex reports usage through its native event stream, which does not provide the matching first-token timestamps for reasoning. These rates characterize streaming generation. The main table measures elapsed time for the entire item, including tool execution and any answer-only follow-up.

### Main results

| Harness and model | Overall (200) | Easy (31) | Medium (60) | Hard (109) | Mean min/item | Scoring receipts |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Codex · GPT-5.6 Sol High | 121/200 (60.5%) | 25/31 (80.6%) | 42/60 (70.0%) | 54/109 (49.5%) | 2.2 | Scores (`work_dirs/runs/harness/codex-high-200-20261201/gpt-5.6-sol-high/scores.json`) |
| OpenCode + Ark · Doubao Seed 2.1 Pro High | 104/200 (52.0%) | 23/31 (74.2%) | 31/60 (51.7%) | 50/109 (45.9%) | 15.0 | Merged scores (`work_dirs/runs/harness/opencode-ark-doubao21pro-final200-20261202/full-200-results.json`) |
| OpenCode + Ark · GLM 5.3 Flash High | 72/200 (36.0%) | 15/31 (48.4%) | 28/60 (46.7%) | 29/109 (26.6%) | 18.2 | Merged scores (`work_dirs/runs/harness/opencode-ark-glm53-final200-20261201/full-200-results.json`) |
| OpenCode + Ark · DeepSeek V4.1 Flash High | 68/200 (34.0%) | 17/31 (54.8%) | 21/60 (35.0%) | 30/109 (27.5%) | 16.0 | Merged scores (`work_dirs/runs/harness/opencode-ark-deepseek1017-final200-20261202/full-200-results.json`) |
| OpenCode + local vLLM · Gemma 4 31B IT | 34/200 (17.0%) | 9/31 (29.0%) | 8/60 (13.3%) | 17/109 (15.6%) | 6.9 | Scores (`work_dirs/runs/harness/opencode-gemma4-31b-64k-final200-20261202/evaluation/scores.json`) |
| OpenCode + local vLLM · Qwen3.8-27B | 30/200 (15.0%) | 11/31 (35.5%) | 13/60 (21.7%) | 6/109 (5.5%) | 33.9 | Scores (`work_dirs/runs/harness/codex-opencode-200-20261130/opencode-tp2-30m/scores.json`) |

Mean item time averages the recorded elapsed time of the 200 scored attempts, from slot admission through completion and including the answer-only follow-up where used.

Joining the six scored receipts on the frozen case numbers gives 29 of 109 hard items for which no system earned credit. On 18 of those items, all six systems returned valid selections and every selection was wrong. The other 11 have at least one format or request error. Case 141 illustrates a downstream failure among the 18. Codex Sol correctly placed the actual water-entry points at 0 and 12 units and cited only the second point when selecting B and D. The question requires an opening at both points, which only grate A provides. [Case 141 solution](../../src/spatial_benchmark/dataset/cases/case_141_opposed_refraction_grates/solution.md) · Codex Sol response (`work_dirs/runs/harness/codex-high-200-20261201/gpt-5.6-sol-high/responses/141/result.json`)

Codex and Seed each recorded one format error. DeepSeek V4.1 Flash recorded seven. GLM recorded two format errors and two terminal request errors. The recorded Ark usage gives list-rate estimates of ¥399.06 for Seed, ¥71.38 for GLM, and ¥94.09 for DeepSeek V4.1 Flash. The GLM and DeepSeek estimates include archived TPM attempts. The Codex weekly quota snapshot moved from 31% used to 37% used during its run. Codex quota snapshots (`work_dirs/runs/harness/codex-high-200-20261201/gpt-5.6-sol-high/quota.jsonl`)

The Seed result combines the 27 pilot items and the 173-item continuation at 15 concurrent slots. The continuation finished in 3 hours 2 minutes and recorded no TPM rejections. Continuation and usage (`work_dirs/runs/harness/opencode-ark-doubao21pro-final200-20261202/full-200-results.json`)

Gemma used three TP2 replicas with a 65,536-token context and three concurrent case slots. The 200-item run took 7 hours 44 minutes. Six cases entered the answer-only follow-up. Case 105 remained truncated after two automatic continuations and counted as one request error. Gemma configuration (`work_dirs/runs/harness/opencode-gemma4-31b-64k-final200-20261202/evaluation/run.json`) · Case 105 receipt (`work_dirs/runs/harness/opencode-gemma4-31b-64k-final200-20261202/evaluation/responses/105/result.json`)

The Qwen run started all 200 cases from the frozen inputs. It took 37 hours 48 minutes and recorded 150 valid boxed selections, 30 format errors, and 20 request errors. Of the 20 request errors, 16 reported an absent assistant message and four supplied no detailed error. In total, 186 cases entered the answer-only follow-up. Qwen locked scores (`work_dirs/runs/harness/codex-opencode-200-20261130/opencode-tp2-30m/scores.json`) · Qwen runtime configuration (`work_dirs/runs/harness/codex-opencode-200-20261130/runtime/qwen-inference-config.json`)

### Results by answer format

The split joins the recorded scores to the answer formats declared by the 200 frozen public packets. Multi-select items require an exact match of the selected set. These groups describe different items and should be read as an accuracy breakdown. Multiple selection accounts for 108 of the 109 intended hard items. Frozen board (`work_dirs/runs/final-200/board.json`) · [Scoring protocol](../benchmark/evaluation.md#answer-formats)

| Harness and model | Single choice (38) | Multi-select (162) |
| --- | ---: | ---: |
| Codex · GPT-5.6 Sol High | 25/38 (65.8%) | 96/162 (59.3%) |
| OpenCode + Ark · Doubao Seed 2.1 Pro High | 26/38 (68.4%) | 78/162 (48.1%) |
| OpenCode + Ark · GLM 5.3 Flash High | 25/38 (65.8%) | 47/162 (29.0%) |
| OpenCode + Ark · DeepSeek V4.1 Flash High | 15/38 (39.5%) | 53/162 (32.7%) |
| OpenCode + local vLLM · Gemma 4 31B IT | 14/38 (36.8%) | 20/162 (12.3%) |
| OpenCode + local vLLM · Qwen3.8-27B | 16/38 (42.1%) | 14/162 (8.6%) |

### Results by reasoning mechanism

Join the six main score receipts to the frozen 200-item board and private reasoning catalog using case IDs and packet SHA-256 hashes. All 200 items have matching tags and all six scored attempts. Keep format and request failures in the denominator. Tags can overlap, and the three motion refinements are subsets of continuous motion. Cases without a listed reasoning tag can still require spatial inference. [Tag definitions](../benchmark/question-types.md#reasoning-tags)

| Reasoning tag | Easy / Medium / Hard | Sol | Doubao | GLM | DeepSeek | Gemma | Qwen |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| `continuous_motion` | 7 / 11 / 41 | 39/59 | 39/59 | 21/59 | 26/59 | 8/59 | 8/59 |
| `interior_extremum` | 0 / 4 / 9 | 10/13 | 8/13 | 7/13 | 7/13 | 1/13 | 3/13 |
| `event_windows` | 1 / 3 / 22 | 16/26 | 18/26 | 7/26 | 12/26 | 3/26 | 2/26 |
| `coupled_motion` | 1 / 4 / 15 | 14/20 | 12/20 | 7/20 | 7/20 | 1/20 | 4/20 |
| `reflection` | 1 / 4 / 11 | 8/16 | 8/16 | 7/16 | 5/16 | 4/16 | 0/16 |
| `shadow_projection` | 1 / 4 / 7 | 6/12 | 7/12 | 3/12 | 3/12 | 1/12 | 1/12 |
| `refraction` | 1 / 0 / 2 | 2/3 | 2/3 | 1/3 | 2/3 | 2/3 | 0/3 |
| No listed reasoning tag | 21 / 43 / 51 | 69/115 | 51/115 | 40/115 | 32/115 | 20/115 | 21/115 |

Sol with Codex and Doubao with OpenCode each solve 39/59 continuous-motion items. Each solves six that the other misses. On the remaining 141 items, Sol leads 82 to 65, accounting for the entire 17-item overall gap. Within the intended hard tier, Doubao leads 24/41 to 21/41 on motion and Sol leads 33/68 to 26/68 on the remaining items. The hard-motion group consists entirely of multiple-select questions, as do 67 of the 68 remaining hard items. These are descriptive comparisons of the evaluated configurations.

Cast-shadow geometry has a low-scoring hard slice. Sol solves 2/7, Doubao 3/7, and each remaining configuration solves at most one. Reflection and shadow appear together in just two items, and refraction has three items, so their scores are most informative as case-level diagnostics. Item 196 is a hard reflection-and-shadow case that all six miss despite valid selections. [Case 196 solution](../../src/spatial_benchmark/dataset/cases/case_196_pool_reflection_shadow_lintel/solution.md)

### GPT-5.6 Sol High harness ablation

The three arms use the same 200 items, GPT-5.6 Sol High, shared evaluator prompts, the same tool capabilities, and a 15-minute exploration window. Each harness keeps its native system instructions, image preprocessing, and context management. OpenCode and DeepSeek Harness use the same public Responses route. Codex uses its native route. Six historical Codex cases encountered an older Python tool behavior that rejected an empty optional PNG name. Comparison provenance (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/comparison-provenance.json`) · Captured client prompts (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/system-prompt-audit/comparison.md`)

| Harness | Overall (200) | Easy (31) | Medium (60) | Hard (109) | Scoring receipts |
| --- | ---: | ---: | ---: | ---: | --- |
| Codex | 121/200 (60.5%) | 25/31 (80.6%) | 42/60 (70.0%) | 54/109 (49.5%) | Scores (`work_dirs/runs/harness/codex-high-200-20261201/gpt-5.6-sol-high/scores.json`) |
| OpenCode | 121/200 (60.5%) | 26/31 (83.9%) | 35/60 (58.3%) | 60/109 (55.0%) | Scores (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/opencode/scores.json`) |
| DeepSeek Harness | 130/200 (65.0%) | 25/31 (80.6%) | 40/60 (66.7%) | 65/109 (59.6%) | Scores (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/deepseek/scores.json`) |

| Paired change | Incorrect to correct | Correct to incorrect | Both correct | Neither earns credit |
| --- | ---: | ---: | ---: | ---: |
| Codex to OpenCode | 22 | 22 | 99 | 57 |
| Codex to DeepSeek Harness | 34 | 25 | 96 | 45 |
| OpenCode to DeepSeek Harness | 28 | 19 | 102 | 51 |

The two public Responses arms yielded 200 valid boxed answers each. DeepSeek Harness scored 4.5 percentage points higher than OpenCode in this run, with a paired item bootstrap 95% interval of −2.0 to +11.0 points. Its net gain over OpenCode was −1 easy, +5 medium, and +5 hard items. The interval describes variation over items from one run per system. Paired predictions (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/paired-200.csv`) · Trace audit (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/same-route-dsh-open-code-audit.md`)

On the 188 matched continuation items with comparable provider usage receipts, DeepSeek Harness used 15.8% more reasoning tokens. Its median case time rose from 101.4 to 118.5 seconds, a 16.9% increase. The extra reasoning tokens arose in rounds following successful tool calls. About 80% of the net increase in those tokens occurred outside the OpenCode-to-DeepSeek recovery group. These measurements describe the complete harnesses. The run leaves the individual effects of prompt wording, context management, and image preprocessing unmeasured. Usage ledger (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/matched-188-responses-usage.json`) · Usage by outcome (`work_dirs/runs/harness/sol56-harness-ablation-200-20261203/post-success-tokens-by-outcome.json`)

### Full DeepSeek V4.1 Flash 1017 High comparison

Cursor is the harness comparison for DeepSeek. It scored 53/200 (26.5%), with 9/31 easy, 22/60 medium, and 22/109 hard items correct. The archived batches score 21/72, 16/70, and 16/58, with five format errors across the combined run. The reported Cursor dashboard totals were US$1,106.63 for the first billing window and about US$500 for the continuation window. Each dashboard figure covers model-level activity in the window. Cursor merged scores (`work_dirs/runs/cursor-deepseek-v41-flash-high-final200-last58-20261201/full-200-results.json`)

The full OpenCode run kept the 15 pilot outcomes and ran the remaining 185 items on the same standard Ark endpoint with 12 case slots. Five continuation cases encountered account TPM 429s and each completed on one isolated retry. The 185-item continuation took 6 hours 26 minutes including those retries. The accounting includes all seven archived TPM attempts across the pilot and continuation. Frozen continuation cohort (`work_dirs/runs/harness/opencode-ark-deepseek1017-final200-20261202/cohort.json`) · Full results and receipts (`work_dirs/runs/harness/opencode-ark-deepseek1017-final200-20261202/full-200-results.json`)

The paired comparison has 40 OpenCode-only correct items, 25 Cursor-only correct items, 28 correct in both runs, and 107 incorrect in both. The net gain of 15 items comprises eight easy, minus one medium, and eight hard items. On the continuation alone OpenCode scored 61/185 and Cursor scored 50/185. OpenCode recorded seven format errors and Cursor recorded five. Their serving provider, image delivery, and tool interfaces differed. 200-item paired table (`work_dirs/runs/harness/opencode-ark-deepseek1017-final200-20261202/paired-200.csv`)

Ark reported 31.903 million uncached input, 195.633 million cached input, and 14.568 million output tokens including reasoning. The usage estimate was ¥6.28 for the pilot and ¥87.80 for the continuation, or ¥94.09 total and ¥0.47 per item. All 6,199 requests with usage were priced at the standard off-peak rates. Another 136 recorded assistant requests have no usage data. The estimate awaits billing reconciliation. The Cursor archive lacks exploration usage for 193 cases. [Ark pricing](https://console.volcengine.com/ark/region:cn-beijing/docs/model-pricing) · Cost reconciliation (`work_dirs/runs/harness/opencode-ark-deepseek1017-final200-20261202/full-200-results.json`)

### Matched DeepSeek V4.1 Flash 1017 High trial

OpenCode used Ark's standard DeepSeek V4.1 Flash 1017 endpoint at high reasoning effort with 15 concurrent cases. The trial reused the 12 GLM pilot items and drew one additional case per tier by seeded sampling. Selection used the frozen case IDs and tiers. All 15 questions, options, and ordered original images matched the archived Cursor inputs. Both runs applied exact-set boxed scoring and used a 15-minute exploration window. The inference provider, image delivery, and available harness interfaces differed. Frozen cohort (`work_dirs/runs/harness/opencode-ark-deepseek1017-paired15-20261202/cohort.json`)

| Setup | Overall | Easy | Medium | Hard | Cases with answer-only follow-up |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cursor | 3/15 (20.0%) | 1/5 | 1/5 | 1/5 | 14/15 |
| OpenCode + Ark | 7/15 (46.7%) | 5/5 | 2/5 | 0/5 | 10/15 |

OpenCode recovered four incorrect answers and one format error (019), and missed one item that Cursor answered correctly (065). Two items were correct in both runs, and seven were incorrect in both. Ark returned account-level TPM 429s for 017 and 065 during the initial dispatch. The first pass took 19 minutes 12 seconds and produced 13 scored answers. Both rejected cases completed on a single retry with the same frozen inputs and settings after the other cases drained. The time from first dispatch to the last retry receipt was 39 minutes 53 seconds. Paired scores and attempt usage (`work_dirs/runs/harness/opencode-ark-deepseek1017-paired15-20261202/paired-summary.json`)

Reported Ark usage was 2.246 million uncached input tokens, 12.144 million cached input tokens, and 0.948 million output tokens including reasoning. At standard off-peak list rates, the observed usage across the first pass and both retries cost an estimated ¥6.28, or ¥0.42 per item. The estimate covers 450 of 462 recorded assistant requests with usage and awaits billing reconciliation. Median throughput was 90.6 tokens per second across 229 streams with at least 1,000 output tokens. The Cursor archive lacks exploration token receipts for 14 of the 15 cases, so it supports no matched cost ratio. [Ark pricing](https://console.volcengine.com/ark/region:cn-beijing/docs/model-pricing) · Usage receipts summary (`work_dirs/runs/harness/opencode-ark-deepseek1017-paired15-20261202/paired-summary.json`)

### Ark concurrency check

OpenCode ran GLM 5.3 Flash High on six disjoint cohorts from the final board, with two rounds each at 6, 12, and 18 case slots. Each round has equal counts of easy, medium, and hard items. The first 12 pilot items and all 72 new items have distinct frozen case IDs. Stream speed includes visible output and reasoning tokens and uses the interval from the first token to the end of a stream with at least 1,000 output tokens. Verified 84-item summary (`work_dirs/runs/harness/opencode-ark-glm53-concurrency-20261201/summary.json`)

| Case slots | New items | Median stream token/s, round 1 / round 2 | Completed items/hour | Parsed answers/hour |
| --- | ---: | ---: | ---: | ---: |
| 6 | 12 | 48.3 / 46.6 | 15.3 | 15.3 |
| 12 | 24 | 51.6 / 53.1 | 15.8 | 15.8 |
| 18 | 36 | 51.5 / 54.4 | 21.2 | 20.0 |

No round logged an Ark 429. At 18 slots the peak observed overlap reached 17 and 18 streams in the two rounds, respectively. The 18-slot setting preserved the target stream speed and gave the highest observed throughput. Cohort differences and long answer-only continuations limit direct attribution of the throughput change to concurrency. The 84-item interim score is 36/84, with two format errors and one request error included. Frozen cohorts (`work_dirs/runs/harness/opencode-ark-glm53-concurrency-20261201/cohort.json`)

The sustained continuation hit the Ark account-level TPM limit at 18 slots. The evaluator retained its 18 completed cases, archived the 429 attempt, and finished the remaining 98 cases at 15 slots, including a fresh run of the rejected item from its frozen packet. The 15-slot continuation took 2 hours 29 minutes, with a median of 55.5 token/s over 807 recorded long streams and no further observed 429. The final 200-item result includes two format errors and two terminal request errors. Reported usage across the complete run and the archived retry prices at ¥71.38 at list rates. This estimate excludes usage the client did not record and has not been reconciled with the Ark bill. Verified 200-item scores (`work_dirs/runs/harness/opencode-ark-glm53-final200-20261201/full-200-results.json`) · Continuation manifest (`work_dirs/runs/harness/opencode-ark-glm53-final200-20261201/cohort.json`)

### Seed 2.1 Pro concurrency check

OpenCode evaluated `doubao-seed-2-1-pro-260915` at high reasoning effort through Ark's Responses API. It used two disjoint cohorts of 12 and 15 cases from the 200-item board, balanced within each round by intended difficulty. Both followed the 15-minute exploration and same-session answer-only protocol. The first round drained before the second started. A synthetic preflight verified ordered image loading, local Python results, and retention of encrypted reasoning items. Frozen cohorts (`work_dirs/runs/harness/opencode-ark-doubao21pro-concurrency-20261202/cohort.json`) · Preflight (`work_dirs/runs/harness/opencode-ark-doubao21pro-concurrency-20261202/preflight/verification.json`)

| Case slots | Observed peak streams | Correct | Format errors | Observed Ark 429 cases | Wall time | Estimated cost |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 12 | 12 | 7/12 | 0 | 0 | 33 min 08 s | ¥24.88 |
| 15 | 15 | 8/15 | 1 | 0 | 31 min 58 s | ¥26.83 |

The two rounds cost an estimated ¥51.72 at list rates from 512 requests with usage. Eleven additional assistant requests lack usage. The observed 429 counts cover the saved provider responses and runner logs. The short, disjoint runs leave sustained throughput and rate limits open. Paired round summary (`work_dirs/runs/harness/opencode-ark-doubao21pro-concurrency-20261202/summary.json`) · [Ark pricing](https://console.volcengine.com/ark/region:cn-beijing/docs/model-pricing)

## Submission review of Questions 100, 173, and 179

The source review uses the PNGs identified by the frozen v1.0 manifests. The revision candidate keeps the same question numbers, option order, tier labels, and answer keys. Only the three affected main inputs and the revised answer-change pair for Question 179 are in the targeted evaluation.

| Question | Finding in the frozen inputs | Revision and check |
| --- | --- | --- |
| 100 | Each relevant marker resolves to a single grid index. A continuous relaxation of the independent raster bounds permits Cut C to hold 2.967 grid cubes against the 3-cube tank. | The stem explicitly locates the marked cut corners at grid intersections and the profile and gauge markers at whole ticks. All five PNG hashes are unchanged. The four Lean option verdicts give CD, with exact capacities of 1/12, 25/12, 7/2, and 16/3. |
| 173 | Visible width of Banner III is 7.039 at the observed marker centers versus a 7.491 reticle. Perturbing the centers within ±3 pixels with the same reference ticks gives 7.564 versus 7.430 and changes the verdict. | Shorten Banners II and III and move the private alternative's panel. The banner bank is the only changed public view. The revised stem specifies projected width at the reticle plane and the strip's full width. A shared-calibration corner check found an angular-width reading that still reverses Banner I after the geometry edit. The raster intervals for projected width propagate through depth projection, clipping, and occlusion without snapping the edges. Lean checks the resulting bounds for each option in both worlds. |
| 179 | The phase plate showed A–D while the slot plate showed I–IV. Joining by the answer letters gives A in both worlds. Interpreting the phase marks as initial phases that must rotate to zero swaps the forward and reverse verdicts. | Mark both plates with I–IV and define a phase as the forward drive index of a strike. Both variants use the same revised stem. The phase plate is the only changed view in either packet. The revised original and edited packets still differ only in Image 1, with keys BCD and AB. |

For Question 173, the ±3-pixel envelope gives a full reticle width of [7.282, 7.677]. The principal widths for options A–D are bounded by [5.038, 7.248], [4.080, 7.046], [7.861, 12.431], and [10.077, 14.039], respectively. These displayed endpoints are rounded outward. The computation measures the reticle's left edge and right marker and propagates its shared depth once after projection to unit depth. Python binds the intervals to the raster measurements and Lean checks their ordering against the reticle for each option. The PNG and proof receipts, numerical counterexamples, and frozen evaluation inputs are in the local revision candidate (`work_dirs/runs/three-item-review-20261208/`).

The table compares one frozen publication attempt with one final revised attempt per question and configuration. Empty selections count as failures. Earlier attempts on revised images with the old wording serve as diagnostic records. The final packets replay 51 Lean declarations and retain the keys CD, CD, and BCD.

| Model and harness | 100 | 173 | 179 | Exact-set correct |
| --- | --- | --- | --- | ---: |
| GPT-5.6 Sol High / Codex | CD → CD | AD → CD | ABD → A | 1/3 → 2/3 |
| Doubao Seed 2.1 Pro High / OpenCode | ABCD → BD | ABD → AD | AB → BCD | 0/3 → 1/3 |
| GLM 5.3 Flash High / OpenCode | D → C | ABD → ABCD | AD → BCD | 0/3 → 1/3 |
| DeepSeek V4.1 Flash High / OpenCode | D → CD | AD → ABD | BCD → BCD | 1/3 → 2/3 |
| Gemma 4 31B IT / OpenCode | ABCD → C | AD → AD | B → BC | 0/3 → 0/3 |
| Qwen3.8-27B / OpenCode | ∅ → ABD | ∅ → ∅ | ∅ → ∅ | 0/3 → 0/3 |
| GPT-5.6 Sol High / OpenCode | CD → CD | ABCD → CD | A → BCD | 1/3 → 3/3 |
| GPT-5.6 Sol High / DeepSeek Harness | CD → CD | CD → ACD | ABD → BCD | 2/3 → 2/3 |

In the independent 179 pair, Codex changes from BCD and ABD on the older packets to BCD and AB on the revised packets. Its revised main attempt reads the 9.5-tick cutoff as 95 and selects A. Doubao's independent pair changes from BCD and BCD to ABCD and BCD. The main and pair attempts therefore give different evidence about model consistency on the same source. These targeted outcomes are recorded alongside the frozen 200-item results. Per-question selections and receipts (`work_dirs/runs/three-item-review-20261208/comparison.json`)

The manuscript reports the frozen 200-question board specified in the supplementary manifests. Codex Sol scores 122/200, Doubao 105/200, GLM 73/200, DeepSeek V4.1 Flash 69/200, Gemma 34/200, and Qwen 30/200. The Sol harness comparison gives 122/200 for Codex, 123/200 for OpenCode, and 130/200 for DeepSeek Harness. Codex and Doubao each solve both variants of 15/30 answer-changing pairs. The archive renders the question packets directly from the frozen scene sources. [Evaluation records](https://huggingface.co/datasets/zx55/RIVE-Bench/tree/v1.1/results)

## Standby IDs

The original public IDs identify the standby cases in the repaired 300-item snapshot.

```text
074 077 079 080 082 083 085 086 087 088 089 092 093 094 097 099 100 106 109 110 115 119 120 122 127 129 130 132 134 138 142 146 147 148 149 150
152 153 154 155 156 159 162 163 168 170 172 173 178 182 185 187 188 189 190 191 195 199 203 204 205 207 208 209 210 212 213 221 222 223 225
231 232 236 241 243 244 251 252 261 264 265 266 270 271 272 273 274 275 278 283 285 286 293 294 295 296 297 299 300
```
