import Spec

namespace GravityStand

theorem transportSign (w : World) (h : w.localU ≠ 0) :
    chosenFar w = (decide (0 < w.localU) == w.handleFar) := by
  cases direction : w.handleFar
  · simp [chosenFar, transportY, direction]
    by_cases positive : 0 < w.localU
    · have : ¬ 0 < -w.localU := by omega
      simp [positive, this] <;> omega
    · have : 0 < -w.localU := by omega
      simp [positive, this] <;> omega
  · simp [chosenFar, transportY, direction]

theorem sourceDetermines {e : Evidence} {w : World} (h : Admissible e w) :
    winner w = sourceWinner e := by
  rcases h with ⟨nz, mount, pose, _, slope, receivers⟩
  simp only [winner, sourceWinner, transportSign w nz, mount, pose, slope, receivers]

theorem optionTrue {e : Evidence} {w : World} {candidate : Cup} (h : Admissible e w)
    (catches : sourceWinner e = candidate) : option w candidate :=
  (sourceDetermines h).trans catches

theorem optionFalse {e : Evidence} {w : World} {candidate : Cup} (h : Admissible e w)
    (misses : sourceWinner e ≠ candidate) : ¬ option w candidate :=
  fun proposed => misses ((sourceDetermines h).symm.trans proposed)

theorem affine_height_difference (w : World) (halfLength a b : Int) :
    heightNumerator w halfLength b - heightNumerator w halfLength a =
      (b - a) * (w.rightZ - w.leftZ) := by
  simp only [heightNumerator, Int.sub_mul, Int.add_mul, Int.mul_sub]
  omega

theorem fallsRight (w : World) {halfLength a b : Int}
    (ab : a < b) (falls : w.rightZ < w.leftZ) :
    heightNumerator w halfLength b < heightNumerator w halfLength a := by
  have difference := affine_height_difference w halfLength a b
  have hpos : 0 < b - a := by omega
  have hneg : w.rightZ - w.leftZ < 0 := by omega
  have negative := Int.mul_neg_of_pos_of_neg hpos hneg
  omega

theorem fallsLeft (w : World) {halfLength a b : Int}
    (ab : a < b) (falls : w.leftZ < w.rightZ) :
    heightNumerator w halfLength a < heightNumerator w halfLength b := by
  have difference := affine_height_difference w halfLength a b
  have hpos : 0 < b - a := by omega
  have hrise : 0 < w.rightZ - w.leftZ := by omega
  have positive := Int.mul_pos hpos hrise
  omega

end GravityStand
