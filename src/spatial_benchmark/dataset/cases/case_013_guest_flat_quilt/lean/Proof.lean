import Spec

namespace Quilt

theorem fold_stationary (positive : Bool) (p : Int)
    (h : if positive then 0 ≤ p else p ≤ 0) :
    fold positive p = p := by
  cases positive <;> simp [fold] at * <;> omega

theorem fold_reflects (positive : Bool) (p : Int)
    (h : if positive then p ≤ 0 else 0 ≤ p) :
    fold positive p = -p := by
  cases positive <;> simp [fold] at * <;> omega

end Quilt
