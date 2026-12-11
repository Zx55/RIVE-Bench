import Spec

namespace PrintJig

theorem doubleMesh (s : Bool) : through 2 s = s := by cases s <;> decide

theorem tripleMesh (s : Bool) : through 3 s = !s := by cases s <;> decide

theorem circleBounds (r cx cy x y : Int) (hr : 0 ≤ r)
    (inside : InCircle r cx cy x y) :
    cx-r ≤ x ∧ x ≤ cx+r ∧ cy-r ≤ y ∧ y ≤ cy+r := by
  have squareNonneg (a : Int) : 0 ≤ a * a := by
    by_cases h : 0 ≤ a
    · exact Int.mul_nonneg h h
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have boundCoordinate (a b : Int) (h : a*a + b*b ≤ r*r) :
      -r ≤ a ∧ a ≤ r := by
    have bb := squareNonneg b
    have aa : a*a ≤ r*r := by omega
    constructor
    · by_cases h : -r ≤ a
      · exact h
      exfalso
      have gt : r < -a := by omega
      have u := Int.mul_lt_mul_of_pos_right gt (show 0 < -a by omega)
      have v := Int.mul_le_mul_of_nonneg_left (Int.le_of_lt gt) hr
      have negSq : (-a)*(-a) = a*a := Int.neg_mul_neg a a
      rw [negSq] at u
      omega
    · by_cases h : a ≤ r
      · exact h
      exfalso
      have gt : r < a := by omega
      have u := Int.mul_lt_mul_of_pos_right gt (show 0 < a by omega)
      have v := Int.mul_le_mul_of_nonneg_left (Int.le_of_lt gt) hr
      omega
  have vx := boundCoordinate (x-cx) (y-cy) inside
  have vy := boundCoordinate (y-cy) (x-cx) (by simpa [Int.add_comm] using inside)
  omega

theorem coversEveryPoint (w : World) (i : Fin 4) (hr : 0 ≤ w.radius)
    (contains : ContainsFace w i) :
    ∀ x y, InCircle w.radius (outputX w) (outputY w) x y → InPad (w.pad i) x y := by
  intro x y h
  have p := circleBounds w.radius (outputX w) (outputY w) x y hr h
  exact ⟨Int.le_trans contains.1 p.1, Int.le_trans p.2.1 contains.2.1,
    Int.le_trans contains.2.2.1 p.2.2.1, Int.le_trans p.2.2.2 contains.2.2.2⟩

theorem everyPointImpliesCovers (w : World) (i : Fin 4)
    (all : ∀ x y, InCircle w.radius (outputX w) (outputY w) x y → InPad (w.pad i) x y) :
    ContainsFace w i := by
  have xm : outputX w - w.radius - outputX w = -w.radius := by omega
  have xp : outputX w + w.radius - outputX w = w.radius := by omega
  have ym : outputY w - w.radius - outputY w = -w.radius := by omega
  have yp : outputY w + w.radius - outputY w = w.radius := by omega
  have left := all (outputX w - w.radius) (outputY w) (by simp [InCircle, xm, Int.neg_mul_neg])
  have right := all (outputX w + w.radius) (outputY w) (by simp [InCircle, xp])
  have low := all (outputX w) (outputY w - w.radius) (by simp [InCircle, ym, Int.neg_mul_neg])
  have high := all (outputX w) (outputY w + w.radius) (by simp [InCircle, yp])
  exact ⟨left.1, right.2.1, low.2.2.1, high.2.2.2⟩

end PrintJig
