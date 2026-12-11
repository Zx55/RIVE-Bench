import Spec

namespace Canopy

open SpatialProofs (Interval)

theorem location {b : Evidence} {w : World} (h : Admissible b w) (k : Brackets b) :
    b.lo < w.ridgeX ∧ w.ridgeX < b.hi := by
  have ml := h.bound_mL
  have mr := h.bound_mR
  unfold Interval.Contains at ml mr
  have hl : 0 ≤ w.leftRise := by omega
  have hr : 0 ≤ w.rightRise := by omega
  have ridge := h.ridge
  have l0 := h.bound_lLo
  have r0 := h.bound_rLo
  have l1 := h.bound_lHi
  have r1 := h.bound_rHi
  unfold Ridge leftZ rightZ at ridge
  simp only [ContainsHeight, leftZ, rightZ] at l0 r0 l1 r1
  refine ⟨?_, ?_⟩
  · by_cases hpos : b.lo < w.ridgeX
    · exact hpos
    · have hx : w.ridgeX ≤ b.lo := by omega
      have t1 := Int.mul_le_mul_of_nonneg_left hx hl
      have t2 := Int.mul_le_mul_of_nonneg_left hx hr
      omega
  · by_cases hpos : w.ridgeX < b.hi
    · exact hpos
    · have hx : b.hi ≤ w.ridgeX := by omega
      have t1 := Int.mul_le_mul_of_nonneg_left hx hl
      have t2 := Int.mul_le_mul_of_nonneg_left hx hr
      omega

theorem soundTrue {b : Evidence} {w : World} {p : Pad} (h : Admissible b w)
    (k : Brackets b) (pFits : PadInside b p) : option w p := by
  have location := location h k
  have pad := h.pad p
  unfold BoundsPad Interval.Contains at pad
  have depth := h.in_depth
  omega

theorem soundWest {b : Evidence} {w : World} {p : Pad} (h : Admissible b w)
    (k : Brackets b) (pWest : (b.pad p).right.hi ≤ b.lo) : ¬ option w p := by
  have location := location h k
  have pad := h.pad p
  unfold BoundsPad Interval.Contains at pad
  omega

theorem soundEast {b : Evidence} {w : World} {p : Pad} (h : Admissible b w)
    (k : Brackets b) (pEast : b.hi ≤ (b.pad p).left.lo) : ¬ option w p := by
  have location := location h k
  have pad := h.pad p
  unfold BoundsPad Interval.Contains at pad
  omega

end Canopy
