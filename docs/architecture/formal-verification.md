# Formal verification for benchmark authoring

Proof generation is an authoring step. The primary solver receives the question, options, and frozen release packet described in the [evaluation protocol](../benchmark/evaluation.md#primary-release-inputs). The proof records the sufficient originals that support the constraints. Review any additional released originals for compatibility with those constraints and with the public wording.

`verification/check.py` coordinates source preparation and proof checking. `verification/evidence/` binds observations to the selected packet and provides shared metrology. `verification/lean/` serializes the instance, runs Lean, and audits its axioms. Case-specific observations and proof modules live with the case.

## Verification obligations

| Obligation | What the artifact establishes |
| --- | --- |
| World answer | For a concrete world, the formal query produces the geometric outcome. Lean checks the programmatic outcome against the formal query. With a determinate outcome, single-choice requires exactly one matching option and multiple-select requires the full set of true option predicates. |
| Source sufficiency | The authored world satisfies the declared source constraints. For a determinate answer, every admissible world gives the same option or the same complete set of true options. To certify insufficient evidence as the answer, check two admissible worlds that satisfy the same source constraints and yield different geometric outcomes. |
| Option verdicts | Bind each answer to its geometric or evidential claim. Lean proves or refutes each substantive option over the admissible worlds. “None of the listed outcomes” can follow from rejection of the other listed geometric outcomes. |
| Image and language agreement | The evaluated render geometry conforms to the certified scene geometry within the declared bounds. The source constraints have provenance in the frozen originals or public setup. An independent blind reviewer checks the intended entity, question semantics, and source-only solution before seeing the labels or private state. |

The source theorem is conditional on the declared observations and model assumptions. Each constraint records which input view and identifiable feature support it, a measurement interval where applicable, and any assumption exposed by the question or justified visually. Private camera parameters and exact hidden coordinates belong to the world proof. Source constraints can use camera parameters estimated from visible anchors with appropriate uncertainty. Prove existence of a consistent world alongside the universal claim to rule out a proof from inconsistent assumptions. Render checks and blind review establish cue readability, instance identity, and correspondence between the English question and the typed query.

For multiple-select, the full set of verified options can be a singleton. For a determinate item with an “Insufficient evidence” choice, prove that the admissible worlds agree on every geometric option. A whole-item “None of the listed outcomes” answer requires ruling out each listed geometric option from the originals. For a primary insufficient-evidence answer, check that both worlds fit the full frozen packet through matched renders or independent source review. An evidence-ablation certificate applies the same two-world check to a reduced observation set. A claim of minimality refers to the eligible source camera pool. Check smaller subsets during authoring, and keep optional target-view images outside that pool.

## Proof inputs and reusable certificates

The private scene JSON binds the typed world, evaluated renderer receipt, selected original hashes, public question and options, and source constraints. The recipe checks the world geometry in exact integer or rational coordinates. The kernel checks the generated statements and their transitive axioms with a pinned toolchain. The checked references keep their query and option definitions in `cases/<case>/lean/Spec.lean` and their reusable case proof steps in `Proof.lean`. The generated instance binds these modules to the frozen numerical values and evidence. The verification receipt records the case module hashes and the shared library hash. [Lean proof validation](https://lean-lang.org/doc/reference/latest/ValidatingProofs/)

Use the simplest certificate that covers the requested quantity. Clearance can compare ordered intervals. A finite routing problem can use a checked path or cut. A continuous sightline or motion needs bounds that cover a whole interval, and a single checked intersection can disprove clearance. Sampled frames can corroborate a continuous certificate during render review.

For ruler readings, document what makes a coordinate discrete in the released inputs, such as a named detent or an explicit premise about marked grid intersections. For continuous coordinates, propagate the raster intervals through the query and check each option against the decision boundary. Cross-view joins use the same fixture identifiers in every relevant view. Option letters serve as scoring identifiers.

The shared floor metrology module fits a homography family to marked RGB grout crossings with pixel uncertainty. Case recipes use the resulting floor-plane intervals for spans or compare whole projected regions to reviewed clear polygons. [Floor bounds implementation](../../src/spatial_benchmark/verification/evidence/floor_bounds.py)

## Camera visibility contracts

A shot can require a visible target witness or exclude an entire target. Use the evaluated camera and guarded scene bounds from the render receipt. For a mirror shot, check that the bounce point is inside the finite pane and the camera frustum, and that both legs miss the occupied bounds before reaching the target. For a shot that must conceal the target, prove that one frustum half-space excludes its whole bounding box. In a single-mirror scene, apply the same test to the reflected virtual box when the reflection must also be absent. A mesh ray audit and RGB inspection verify that the declared witness is represented in the actual frame.

The camera contract describes what each supplied photograph can show. The answer certificate checks the separate hypothetical observer named in the question. The entryway uses registered image bounds for the mat and target, explicit eye height, and consecutive clear volumes. Lean checks the extrema for each volume and validates the authored blockers against the rendered scene. See [entryway source proof](../research/reference-pilots.md#entryway-camera-and-route-certificates).

## Regression checks

Challenge a recipe with an answer-changing intervention, stale original hashes, and observation ranges that straddle the decision boundary. Include a relevant obstruction or changed camera pose when a proof relies on a clear path or visibility contract. A partial certificate remains a development result. The [reference pilots](../research/reference-pilots.md) record the checked examples. [Authoring workflow](authoring.md) · [Verification commands](../usage/README.md#verify-a-frozen-scene-with-lean)
