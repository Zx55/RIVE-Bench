import Spec

namespace RotaryGuards

theorem singleOpeningFromEndpoints {lo hi first last : Int}
    (contained : 0 < openingMargin (lo, hi) first last) :
    lo < first ∧ first < hi ∧ lo < last ∧ last < hi := by
  unfold openingMargin at contained
  simp only [Int.lt_min] at contained
  omega

end RotaryGuards
