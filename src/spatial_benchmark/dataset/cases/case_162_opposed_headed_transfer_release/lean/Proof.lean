import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

private theorem strictBlendLower {bound a b m n : Int}
    (ha : bound < a) (hb : bound < b) (hm : 0 ≤ m) (hn : 0 ≤ n)
    (hpos : 0 < m + n) :
    (m + n) * bound < m * a + n * b := by
  rw [Int.add_mul]
  by_cases hm_pos : 0 < m
  · have hl := Int.mul_lt_mul_of_pos_left ha hm_pos
    have hr := Int.mul_le_mul_of_nonneg_left (Int.le_of_lt hb) hn
    omega
  · have hn_pos : 0 < n := by omega
    have hl := Int.mul_le_mul_of_nonneg_left (Int.le_of_lt ha) hm
    have hr := Int.mul_lt_mul_of_pos_left hb hn_pos
    omega

/-- Between consecutive drive events the unwrapped gap is affine. Multiplying
by a shared positive denominator gives these nonnegative endpoint weights. -/
theorem sweep_interpolation {lower upper a b m n : Int}
    (hal : lower < a) (hau : a < upper) (hbl : lower < b) (hbu : b < upper)
    (hm : 0 ≤ m) (hn : 0 ≤ n) (hpos : 0 < m + n) :
    (m + n) * lower < m * a + n * b ∧ m * a + n * b < (m + n) * upper := by
  constructor
  · exact strictBlendLower hal hbl hm hn hpos
  · have hna : -upper < -a := by omega
    have hnb : -upper < -b := by omega
    have reflected := strictBlendLower hna hnb hm hn hpos
    simp only [Int.mul_neg] at reflected
    omega

theorem checkedSweepBetweenEvents {s : List Int} {option : Nat} {north south a b m n : Int}
    (hcheck : clearSweep s option north south = true)
    (ha : a ∈ sampledGaps s option north south)
    (hb : b ∈ sampledGaps s option north south)
    (hm : 0 ≤ m) (hn : 0 ≤ n) (hpos : 0 < m + n) :
    (m + n) * s[23]! < m * a + n * b ∧
      m * a + n * b < (m + n) * (4*s[22]! - s[23]!) := by
  unfold clearSweep at hcheck
  have bounds := List.all_eq_true.mp hcheck
  have left := of_decide_eq_true (bounds a ha)
  have right := of_decide_eq_true (bounds b hb)
  exact sweep_interpolation left.1 left.2 right.1 right.2 hm hn hpos

end Survey
