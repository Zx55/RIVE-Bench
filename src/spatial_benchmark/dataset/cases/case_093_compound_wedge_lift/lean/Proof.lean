import Spec

namespace CompoundLift

theorem monotoneHeight (w : World) {s t : Int} (h : s ≤ t)
    (h1 : 0 ≤ w.firstSlope) (h2 : 0 ≤ w.secondSlope) :
    twiceRise w s ≤ twiceRise w t := by
  have i : max 0 (s-w.firstOnset) ≤ max 0 (t-w.firstOnset) := by omega
  have j : max 0 (s-w.secondOnset) ≤ max 0 (t-w.secondOnset) := by omega
  have a := Int.mul_le_mul_of_nonneg_left i h1
  have b := Int.mul_le_mul_of_nonneg_left j h2
  unfold twiceRise
  omega

theorem completeStroke (w : World) (k : Option)
    (h1 : 0 ≤ w.firstSlope) (h2 : 0 ≤ w.secondSlope) :
    outcome w k ↔ ∃ t : Int,
      (shoulder w k).beginX ≤ t ∧ t ≤ last w (shoulder w k) ∧
      2*(shoulder w k).underside ≤ twiceRise w t := by
  constructor
  · intro hit
    unfold outcome heightMargin longitudinalMargin at hit
    exact ⟨last w (shoulder w k), by omega, by omega, by omega⟩
  · rintro ⟨t, a, b, c⟩
    have level := monotoneHeight w b h1 h2
    unfold outcome heightMargin longitudinalMargin
    omega

end CompoundLift
