import Spec

namespace KeyholeShelves

open SpatialProofs

theorem atIsFeasible {w : World} {k : Option} {s r : Int} (shown : At w k s r) :
    CanWithin w k r := by
  unfold At at shown
  unfold CanWithin
  simp only
  omega

theorem feasibleHasWitness {w : World} {k : Option} {r : Int} (shown : CanWithin w k r) :
    ∃ s, At w k s r := by
  let s := max (-202) (max ((w.shelf k).west - r) ((w.shelf k).east - r))
  refine ⟨s, ?_⟩
  unfold CanWithin at shown
  simp only at shown
  unfold At s
  omega

theorem photographedWindow {e : Observation} {w : World} {k : Option} {s : Int}
    (seen : Admits e w) (predicted : Predicts e k s) :
    At w k s 18 := by
  have ⟨wl, wh⟩ := seen.1 k
  have ⟨el, eh⟩ := seen.2 k
  unfold Predicts at predicted
  unfold At
  omega

theorem fitFromBounds {e : Observation} {w : World} {k : Option} {s : Int}
    (seen : Admits e w) (predicted : Predicts e k s) :
    CanWithin w k 18 := atIsFeasible (photographedWindow seen predicted)

theorem disjointFromBounds {e : Observation} {w : World} {k : Option}
    (seen : Admits e w) (disjoint : TooFar e k) :
    ¬ CanWithin w k 27 := by
  have ⟨wl, wh⟩ := seen.1 k
  have ⟨el, eh⟩ := seen.2 k
  intro possible
  have ⟨s, both⟩ := feasibleHasWitness possible
  unfold At at both
  cases disjoint with
  | inl a => omega
  | inr b => omega

private theorem shaftRemainsClear {required s p : Int}
    (low : 0 ≤ p) (high : p ≤ s) (stop : s ≤ required + 18) : ShankFree required p := by
  unfold ShankFree
  omega

theorem wholeSlide {w : World} {k : Option} {s p : Int}
    (target : At w k s 18) (start : 0 ≤ p) (finish : p ≤ s) :
    MovementFree w k p := by
  have ⟨_, sHi, _, wHi, _, eHi⟩ := target
  refine ⟨?_, ?_, shaftRemainsClear start finish wHi, shaftRemainsClear start finish eHi⟩
  · omega
  · omega

end KeyholeShelves
