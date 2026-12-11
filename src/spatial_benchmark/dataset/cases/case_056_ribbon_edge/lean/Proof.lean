import Spec

namespace RibbonEdge

open SpatialProofs (Interval)

theorem leftBound {e : Evidence} {w : World} {i : Fin 4} (info : Admits e w) :
    InBand (leftI e i) w.den (leftLen w i) := by
  have hc := info.2.2.1
  have uv := info.2.2.2.2.2.2.2 i
  have hu := uv.1.2
  have hv := uv.2.2
  unfold InBand at *
  unfold leftLen leftI
  simp only [Int.add_mul]
  omega

theorem rightBound {e : Evidence} {w : World} {i : Fin 4} (info : Admits e w) :
    InBand (rightI e i) w.den (rightLen w i) := by
  have hc := info.2.2.2.1
  have span := info.2.1
  have uv := info.2.2.2.2.2.2.2 i
  have hu := uv.1.2
  have hv := uv.2.2
  unfold InBand at *
  unfold rightLen rightI
  simp only [Int.add_mul, Int.sub_mul, Int.mul_assoc]
  omega

theorem matching {e : Evidence} {w : World} {i : Fin 4} (info : Admits e w) (r : Bool) :
    matchAt e i r ↔ matchAt w.chart i r := by
  have uv := info.2.2.2.2.2.2.2 i
  unfold matchAt
  dsimp only
  rw [uv.1.1, uv.2.1, info.2.2.2.2.2.1, info.2.2.2.2.2.2.1]

theorem below {a b : Interval} {d x y : Int} (hd : 0 < d) (left : InBand a d x)
    (right : InBand b d y) (gap : a.hi < b.lo) : x < y :=
  Int.lt_of_le_of_lt left.2
    (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right gap hd) right.1)

theorem atMost {a b : Interval} {d x y : Int} (hd : 0 ≤ d)
    (left : InBand a d x) (right : InBand b d y) (gap : a.hi ≤ b.lo) : x ≤ y :=
  Int.le_trans left.2 (Int.le_trans (Int.mul_le_mul_of_nonneg_right gap hd) right.1)

theorem certifyIn {e : Evidence} {w : World} {i : Fin 4}
    (info : Admits e w) (guard : guardIn e i) : Fits w i := by
  have t := info.2.2.2.2.1
  have hd := Int.le_of_lt info.1
  rcases guard with hl | hr
  · exact Or.inl ⟨(matching info false).1 hl.1, atMost hd (leftBound info) t hl.2⟩
  · exact Or.inr (Or.inl ⟨(matching info true).1 hr.1, atMost hd (rightBound info) t hr.2⟩)

theorem threeCosts {e : Evidence} {w : World} {i : Fin 4} (info : Admits e w)
    (feasible : Physical w)
    (lg : e.tape.hi < 2*e.left.lo + e.right.lo + 2*e.span.lo)
    (rg : e.tape.hi < e.left.lo + 2*e.right.lo + 2*e.span.lo) :
    w.chart.tape < leftLen w i + fullLap w ∧ w.chart.tape < rightLen w i + fullLap w := by
  have l := info.2.2.1.1
  have r := info.2.2.2.1.1
  have b := info.2.1.1
  have t := info.2.2.2.2.1.2
  have fl := Int.mul_lt_mul_of_pos_right lg info.1
  have fr := Int.mul_lt_mul_of_pos_right rg info.1
  have point := feasible.2.2.2.2.2 i
  unfold leftLen rightLen fullLap at *
  dsimp only at *
  simp only [Int.add_mul, Int.mul_assoc] at fl fr
  omega

theorem certifyOut {e : Evidence} {w : World} {i : Fin 4}
    (info : Admits e w) (feasible : Physical w) (guard : guardOut e i) : ¬ Fits w i := by
  intro route
  have t := info.2.2.2.2.1
  have detour := threeCosts (i := i) info feasible guard.2.2.1 guard.2.2.2
  rcases route with left | right | leftLong | rightLong
  · rcases guard.1 with absent | far
    · exact absent ((matching info false).2 left.1)
    · exact (Int.not_lt.mpr left.2) (below info.1 t (leftBound info) far)
  · rcases guard.2.1 with absent | far
    · exact absent ((matching info true).2 right.1)
    · exact (Int.not_lt.mpr right.2) (below info.1 t (rightBound info) far)
  · exact (Int.not_lt.mpr leftLong.2) detour.1
  · exact (Int.not_lt.mpr rightLong.2) detour.2

theorem alternateReturns (a b : Bool) :
    Bool.xor (Bool.xor a b) a = b := by cases a <;> cases b <;> decide

end RibbonEdge
