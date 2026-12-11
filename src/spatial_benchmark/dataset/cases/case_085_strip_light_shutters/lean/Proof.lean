import Spec

namespace StripShutters

theorem contiguousCover {a b c d lo hi : Int}
    (start : a ≤ lo) (bridge : c ≤ b) (finish : hi ≤ d) :
    ∀ s, lo ≤ s → s ≤ hi → (a ≤ s ∧ s ≤ b) ∨ (c ≤ s ∧ s ≤ d) := by
  intro s lower upper
  by_cases before : s ≤ b
  · left
    omega
  · right
    omega

end StripShutters
