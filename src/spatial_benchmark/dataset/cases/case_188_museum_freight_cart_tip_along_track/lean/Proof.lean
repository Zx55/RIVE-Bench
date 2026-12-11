import Spec

namespace FreightCart

-- Each positive run length is a weight. When the two contacts straddle a
-- junction their secant grade stays between the adjacent grades.
theorem secantBounds {lo hi a b ds dt : Int}
    (hds : 0 ≤ ds) (hdt : 0 ≤ dt) (ha : lo ≤ a ∧ a ≤ hi)
    (hb : lo ≤ b ∧ b ≤ hi) :
    lo * (ds + dt) ≤ a * ds + b * dt ∧ a * ds + b * dt ≤ hi * (ds + dt) := by
  simp only [Int.mul_add]
  exact ⟨Int.add_le_add (Int.mul_le_mul_of_nonneg_right ha.1 hds)
             (Int.mul_le_mul_of_nonneg_right hb.1 hdt),
         Int.add_le_add (Int.mul_le_mul_of_nonneg_right ha.2 hds)
             (Int.mul_le_mul_of_nonneg_right hb.2 hdt)⟩

end FreightCart
