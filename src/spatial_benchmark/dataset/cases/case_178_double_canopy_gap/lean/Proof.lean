import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

def gatesBase : List Int := [0, 12, -12, 20, -32, 32, -16, 2, 34, 18, 1]
def gatesShifted : List Int := [16, 12, -12, 20, -32, 32, -16, 2, 34, 18, 1]

theorem base_A_covered (x y d : Int) (positive : 0 < d) (within : x ≤ d) :
    phaseCovers gatesBase "A" x y d := by
  change -32 < -17 ∧ -15 < 32 ∧
      (d * (-15) < d * 12 - 20 * x ∨
       d * (-12) + 20 * y < d * (-17) ∨
       d * (-12) + 20 * y < d * 12 - 20 * x)
  omega

theorem base_D_covered (x y d : Int) (positive : 0 < d) (within : y ≤ d) :
    phaseCovers gatesBase "D" x y d := by
  change (-32 : Int) < 17 ∧ (19 : Int) < 32 ∧
      (d * 19 < d * 12 - 20 * x ∨
       d * (-12) + 20 * y < d * 17 ∨
       d * (-12) + 20 * y < d * 12 - 20 * x)
  omega

theorem base_B_visible_only_at_endpoints :
    phaseCovers gatesBase "B" 1 0 1 ∧
    phaseCovers gatesBase "B" 0 1 1 ∧
    3^2 + 4^2 = (5 : Int)^2 ∧
    ¬ phaseCovers gatesBase "B" 3 4 5 := by decide

theorem base_C_outside (x y d : Int) : ¬ phaseCovers gatesBase "C" x y d := by
  change ¬ ((-32 : Int) < 33 ∧ (35 : Int) < 32 ∧
      (d * 35 < d * 12 - 20 * x ∨
       d * (-12) + 20 * y < d * 33 ∨
       d * (-12) + 20 * y < d * 12 - 20 * x))
  omega

theorem shifted_A_covered (x y d : Int) (positive : 0 < d) (within : x ≤ d) :
    phaseCovers gatesShifted "A" x y d := by
  change -32 < -17 ∧ -15 < 32 ∧
      (d * (-15) < d * 28 - 20 * x ∨
       d * 4 + 20 * y < d * (-17) ∨
       d * 4 + 20 * y < d * 28 - 20 * x)
  omega

theorem shifted_B_covered (x y d : Int) (positive : 0 < d) (within : x ≤ d) :
    phaseCovers gatesShifted "B" x y d := by
  change (-32 : Int) < 1 ∧ (3 : Int) < 32 ∧
      (d * 3 < d * 28 - 20 * x ∨
       d * 4 + 20 * y < d * 1 ∨
       d * 4 + 20 * y < d * 28 - 20 * x)
  omega

theorem shifted_D_exposed :
    3^2 + 4^2 = (5 : Int)^2 ∧ ¬ phaseCovers gatesShifted "D" 3 4 5 := by
  decide

end Survey
