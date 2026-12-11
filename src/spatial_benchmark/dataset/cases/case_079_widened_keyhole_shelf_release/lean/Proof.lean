import Spec

namespace KeyholeRelease

open SpatialProofs

theorem atIsFeasible {w : World} {k : Option} {s r : Int} (shown : At w k s r) :
    CanWithin w k r := by
  unfold At at shown
  unfold CanWithin
  simp only
  omega

theorem feasibleHasWitness {w : World} {k : Option} {r : Int} (shown : CanWithin w k r) :
    ∃ s, At w k s r := by
  let s := max (-360) (max ((w.shelf k).left - r) ((w.shelf k).right - r))
  refine ⟨s, ?_⟩
  unfold CanWithin at shown
  simp only at shown
  unfold At s
  omega

theorem photographedWindow {e : Observation} {w : World} {k : Option} {s : Int}
    (seen : Admits e w) (predicted : Predicts e k s) :
    At w k s 33 := by
  have ⟨wl, wh⟩ := seen.1 k
  have ⟨el, eh⟩ := seen.2 k
  unfold Predicts at predicted
  unfold At
  omega

theorem fitFromBounds {e : Observation} {w : World} {k : Option} {s : Int}
    (seen : Admits e w) (predicted : Predicts e k s) :
    CanWithin w k 33 := atIsFeasible (photographedWindow seen predicted)

theorem disjointFromBounds {e : Observation} {w : World} {k : Option}
    (seen : Admits e w) (disjoint : TooFar e k) :
    ¬ CanWithin w k 63 := by
  have ⟨wl, wh⟩ := seen.1 k
  have ⟨el, eh⟩ := seen.2 k
  intro possible
  have ⟨s, both⟩ := feasibleHasWitness possible
  unfold At at both
  cases disjoint with
  | inl a => omega
  | inr b => omega

private theorem shaftRemainsClear {required s p scale : Int}
    (positive : 0 < scale) (low : 0 ≤ p) (high : p ≤ s * scale)
    (stop : s ≤ required + 33) : ShankFree required p scale := by
  have lifted := Int.mul_le_mul_of_nonneg_right stop (Int.le_of_lt positive)
  rw [Int.add_mul] at lifted
  unfold ShankFree
  omega

theorem wholeSlide {w : World} {k : Option} {s p scale : Int}
    (target : At w k s 33) (positive : 0 < scale)
    (start : 0 ≤ p) (finish : p ≤ s * scale) :
    MotionFree w k p scale := by
  have ⟨_, sHi, _, wHi, _, eHi⟩ := target
  have lifted := Int.mul_le_mul_of_nonneg_right sHi (Int.le_of_lt positive)
  exact ⟨by omega, by omega, shaftRemainsClear positive start finish wHi,
    shaftRemainsClear positive start finish eHi⟩

end KeyholeRelease
