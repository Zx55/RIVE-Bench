import Spec

namespace DripPlate

theorem productMonotone {l r x y : Int} (nonnegL : 0 ≤ l) (nonnegR : 0 ≤ r)
    (left : l ≤ x) (right : r ≤ y) : l * r ≤ x * y :=
  Int.le_trans (Int.mul_le_mul_of_nonneg_right left nonnegR)
    (Int.mul_le_mul_of_nonneg_left right (Int.le_trans nonnegL left))

theorem productBounds {a b : Band} {x y : Int} (hX : bounded a x) (hY : bounded b y)
    (hA : 0 ≤ a.lo) (hB : 0 ≤ b.lo) :
    a.lo * b.lo ≤ x * y ∧ x * y ≤ a.hi * b.hi :=
  ⟨productMonotone hA hB hX.1 hY.1,
    productMonotone (Int.le_trans hA hX.1) (Int.le_trans hB hY.1) hX.2 hY.2⟩

theorem stableSource {g : Grade} {m : Opening} {such : SourceGrade} {slot : SourceMouth}
    (seenPlate : registerGrade such g) (seenMouth : registerMouth slot m)
    (valid : StableLanding such slot) : Catches g m := by
  rcases seenPlate with ⟨eastG, frontG, width, depth, xRise, yRise⟩
  rcases seenMouth with ⟨eastM, frontM, lx, hx, ly, hy⟩
  rcases valid with ⟨east, front, pX, pY, pW, pD, pLo, pHi, edge, xl, xh, yl, yh⟩
  obtain ⟨obsLo, obsHi⟩ := productBounds width yRise pW (Int.le_of_lt pY)
  have edgeMin := (productBounds depth xRise pD (Int.le_of_lt pX)).1
  have innerLo := (productBounds ly xRise pLo (Int.le_of_lt pX)).2
  have innerHi := (productBounds hy xRise pHi (Int.le_of_lt pX)).1
  change g.east = m.east ∧ g.front = m.front ∧ 0 < g.xRise ∧ 0 < g.yRise ∧
    g.width * g.yRise < g.depth * g.xRise ∧ m.xLo < g.width ∧ g.width < m.xHi ∧
    m.yLo * g.xRise < g.width * g.yRise ∧ g.width * g.yRise < m.yHi * g.xRise
  refine ⟨eastG.symm.trans (east.trans eastM), frontG.symm.trans (front.trans frontM), ?_, ?_,
    by omega, ?_, ?_, by omega, by omega⟩
  · have := xRise.1
    omega
  · have := yRise.1
    omega
  · have := lx.2
    have := width.1
    omega
  · have := hx.1
    have := width.2
    omega

theorem rejectedSource {g : Grade} {m : Opening} {such : SourceGrade} {slot : SourceMouth}
    (seenPlate : registerGrade such g) (seenMouth : registerMouth slot m)
    (opposite : OtherQuadrant such slot) : ¬ Catches g m := by
  intro caught
  rcases opposite with east | front
  · exact east (seenPlate.1.trans (caught.1.trans seenMouth.1.symm))
  · exact front (seenPlate.2.1.trans (caught.2.1.trans seenMouth.2.1.symm))

end DripPlate
