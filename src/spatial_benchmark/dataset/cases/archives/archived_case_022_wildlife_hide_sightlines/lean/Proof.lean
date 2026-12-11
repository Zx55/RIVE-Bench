import Spec

namespace WildlifeHide

/- Each ray coordinate and the matching edge vary affinely through one baffle.
   Numerators of the gap at any interpolated depth are a nonnegative linear
   combination of the two endpoint gaps. Positivity at the ends is sufficient. -/
theorem affine_clear (u v left right : Int)
    (hu : 0 ≤ u) (hv : 0 ≤ v) (total : 0 < u + v)
    (clearL : 0 < left) (clearR : 0 < right) : 0 < u * left + v * right := by
  by_cases positiveU : 0 < u
  · have p := Int.mul_pos positiveU clearL
    have q := Int.mul_nonneg hv (Int.le_of_lt clearR)
    omega
  · have positiveV : 0 < v := by omega
    have p := Int.mul_nonneg hu (Int.le_of_lt clearL)
    have q := Int.mul_pos positiveV clearR
    omega

theorem certified_pass (seen : Fin 16 → Bound) (values : Fin 16 → Int) (d : Int)
    (hd : 0 < d) (observed : Bounded seen values d)
    (positive : ∀ i, 0 < (seen i).lo) : Clears values := by
  intro i
  exact Int.lt_of_lt_of_le (Int.mul_pos (positive i) hd) (observed i).1

theorem certified_block (seen : Fin 16 → Bound) (values : Fin 16 → Int) (d : Int)
    (hd : 0 < d) (observed : Bounded seen values d)
    (i : Fin 16) (negative : (seen i).hi < 0) : ¬ Clears values := by
  intro clear
  have hi := Int.lt_of_le_of_lt (observed i).2 (Int.mul_neg_of_neg_of_pos negative hd)
  have low := clear i
  omega

end WildlifeHide
