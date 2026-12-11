import Spec

namespace BakeryTransfer

-- A continuous, disjoint, nonbranching common-deck guide cannot change its
-- side-to-side order. The strict inequalities are the finite consequence of
-- the visible construction and the stated hidden-cover engineering premise.
theorem orderedFourRanks
    (a b c d : Int)
    (ha : 0 ≤ a) (hab : a < b) (hbc : b < c) (hcd : c < d) (hd : d ≤ 3) :
    a = 0 ∧ b = 1 ∧ c = 2 ∧ d = 3 := by
  omega

theorem verifiedOption
    {e : Evidence} {w : World} {pick : Choice} (h : Admissible e w)
    (bound : ∀ p m, ContainsPoint e.gate p → ContainsMouth (e.mouths pick) m →
        clearedMouth m p e.radius) :
    Passes w pick := by
  unfold Passes
  rw [h.radius]
  exact bound _ _ h.gate (h.mouths pick)

theorem rejectedOption
    {e : Evidence} {w : World} {pick : Choice} (h : Admissible e w)
    (bound : ∀ p m, ContainsPoint e.gate p → ContainsMouth (e.mouths pick) m →
        ¬ clearedMouth m p e.radius) :
    ¬ Passes w pick := by
  unfold Passes
  rw [h.radius]
  exact bound _ _ h.gate (h.mouths pick)

end BakeryTransfer
