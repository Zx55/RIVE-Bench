import Spec

namespace CordPatio

private theorem combineRight (d n a b u : Int) (p : 0 < n ∧ n < d)
    (h0 : a ≤ u) (h1 : b ≤ u) : mix d n a b ≤ d*u := by
  have ha := Int.mul_le_mul_of_nonneg_left h0 (show 0 ≤ d-n by omega)
  have hb := Int.mul_le_mul_of_nonneg_left h1 (show 0 ≤ n by omega)
  have hc : (d-n)*u + n*u = d*u := by rw [← Int.add_mul]; congr 1; omega
  unfold mix
  omega

private theorem combineLeft (d n a b u : Int) (p : 0 < n ∧ n < d)
    (h0 : u ≤ a) (h1 : u ≤ b) : d*u ≤ mix d n a b := by
  have ha := Int.mul_le_mul_of_nonneg_left h0 (show 0 ≤ d-n by omega)
  have hb := Int.mul_le_mul_of_nonneg_left h1 (show 0 ≤ n by omega)
  have hc : (d-n)*u + n*u = d*u := by rw [← Int.add_mul]; congr 1; omega
  unfold mix
  omega

theorem missesBelow (d n edge scale a b : Int) (p : 0 < n ∧ n < d)
    (h0 : a ≤ edge) (h1 : b ≤ edge) : ¬ StrictAxis d n edge scale a b :=
  by
    intro h
    have limit := combineRight d n a b edge p h0 h1
    have edgeLt := h.1
    omega

theorem missesAbove (d n edge scale a b : Int) (p : 0 < n ∧ n < d)
    (h0 : edge + 1000*scale ≤ a) (h1 : edge + 1000*scale ≤ b) :
    ¬ StrictAxis d n edge scale a b :=
  by
    intro h
    have limit := combineLeft d n a b (edge+1000*scale) p h0 h1
    have edgeGt := h.2
    omega

end CordPatio
