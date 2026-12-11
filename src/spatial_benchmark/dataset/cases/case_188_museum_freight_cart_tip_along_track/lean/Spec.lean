import SpatialProofs

namespace FreightCart

inductive Load | a | b | c | d

structure State where
  half : Int
  upRun : Int
  downRun : Int
  loA : Int
  hiA : Int
  loB : Int
  hiB : Int
  loC : Int
  hiC : Int
  loD : Int
  hiD : Int

-- Both extreme grade values are attained. The gravity intercept is affine in
-- the secant pitch, so checking the interval endpoints suffices for the trip.
def passes (s : State) : Load → Prop
  | .a => -s.half < s.loA ∧ s.loA ≤ s.hiA ∧ s.hiA < s.half
  | .b => -s.half < s.loB ∧ s.loB ≤ s.hiB ∧ s.hiB < s.half
  | .c => -s.half < s.loC ∧ s.loC ≤ s.hiC ∧ s.hiC < s.half
  | .d => -s.half < s.loD ∧ s.loD ≤ s.hiD ∧ s.hiD < s.half

instance (s : State) (l : Load) : Decidable (passes s l) := by
  cases l <;> simp only [passes] <;> infer_instance

end FreightCart
