import Spec

namespace ChaseCord

theorem squaresMonotone {x y : Int} (hx : 0 ≤ x) (ord : x ≤ y) :
    x*x ≤ y*y :=
  Int.le_trans (Int.mul_le_mul_of_nonneg_right ord hx)
    (Int.mul_le_mul_of_nonneg_left ord (Int.le_trans hx ord))

theorem surveyBounds {s : Source} {w : Measures} (seen : Admits s w) :
    spanLow s ≤ span w ∧ span w ≤ spanHigh s ∧ riseLow s ≤ rise w ∧ rise w ≤ riseHigh s := by
  rcases seen with ⟨⟨ol, oh⟩, ⟨fl, fh⟩, ⟨rl, rh⟩, ⟨ll, lh⟩, ⟨hl, hh⟩⟩
  unfold spanLow spanHigh riseLow riseHigh span rise
  exact ⟨by omega, by omega, by omega, by omega⟩

theorem squareBounds {s : Source} {w : Measures} (valid : Valid s) (seen : Admits s w) :
    quadrance (spanLow s) (riseLow s) ≤ cordSquare w ∧
    cordSquare w ≤ quadrance (spanHigh s) (riseHigh s) := by
  rcases surveyBounds seen with ⟨xl, xh, yl, yh⟩
  have xlower := squaresMonotone valid.1 xl
  have ylower := squaresMonotone valid.2 yl
  have xupper := squaresMonotone (Int.le_trans valid.1 xl) xh
  have yupper := squaresMonotone (Int.le_trans valid.2 yl) yh
  unfold cordSquare quadrance
  constructor <;> omega

theorem sourceEnough {s : Source} {w : Measures} {n : Int}
    (valid : Valid s) (seen : Admits s w) (enough : EnoughEvery s n) : Fits w n :=
  ⟨enough.1, Int.le_trans (squareBounds valid seen).2 enough.2⟩

theorem sourceShort {s : Source} {w : Measures} {n : Int}
    (valid : Valid s) (seen : Admits s w) (short : TooShortEvery s n) : ¬ Fits w n := by
  intro fits
  have a := (squareBounds valid seen).1
  have b := fits.2
  unfold TooShortEvery at short
  omega

theorem sourceShortest {s : Source} {w : Measures} {c : Fin 4 → Int} {i : Fin 4}
    (valid : Valid s) (seen : Admits s w)
    (enough : EnoughEvery s (c i)) (shorter : ∀ j, c j < c i → TooShortEvery s (c j)) :
    Shortest w c i :=
  ⟨sourceEnough valid seen enough, fun j h => sourceShort valid seen (shorter j h)⟩

theorem differentShortest {w : Measures} {c : Fin 4 → Int} {i j : Fin 4}
    (choice : Shortest w c i) (distinct : c i ≠ c j) : ¬ Shortest w c j := by
  intro alternative
  rcases Int.lt_trichotomy (c i) (c j) with lt | eq | gt
  · exact alternative.2 i lt choice.1
  · exact distinct eq
  · exact choice.2 j gt alternative.1

end ChaseCord
