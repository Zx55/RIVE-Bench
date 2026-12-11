import Spec

namespace Courtyard

theorem obstructed {e : Evidence} {w : Scene} (h : Admissible e w) {p : Pick}
    (fit : Fits e p) : Blocks w p := by
  refine ⟨integer e.sample, h.inner _ _ ⟨?_, ?_⟩⟩
  · simpa only [Band.covers, integer, Int.mul_one] using And.intro fit.1 fit.2.1
  · let ray := (w.line p).atX (integer e.sample)
    have bracket := h.sampled p
    have nonneg := Int.le_of_lt ray.pos
    exact ⟨Int.le_trans (Int.mul_le_mul_of_nonneg_right fit.2.2.1 nonneg) bracket.1,
      Int.le_trans bracket.2 (Int.mul_le_mul_of_nonneg_right fit.2.2.2 nonneg)⟩

theorem clear {e : Evidence} {w : Scene} (h : Admissible e w) {p : Pick}
    (miss : Avoids e p) : ¬ Blocks w p := by
  rintro ⟨x, hit⟩
  let y := (w.line p).atX x
  have body := h.outer x y hit
  have line := h.bounded p x body.1
  cases miss with
  | inl below =>
    have distinct := Int.mul_lt_mul_of_pos_right below y.pos
    exact (Int.not_lt.mpr (Int.le_trans body.2.1 line.2)) distinct
  | inr above =>
    have distinct := Int.mul_lt_mul_of_pos_right above y.pos
    exact (Int.not_lt.mpr (Int.le_trans line.1 body.2.2)) distinct

end Courtyard
