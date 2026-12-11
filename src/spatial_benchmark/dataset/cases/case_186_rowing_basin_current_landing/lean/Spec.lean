import SpatialProofs

namespace QuayCurrent

inductive Landing | a | b | c | d

structure State where
  intercept : Int
  drift : Int
  advance : Int
  nearA : Int
  farA : Int
  nearB : Int
  farB : Int
  nearC : Int
  farC : Int
  nearD : Int
  farD : Int

-- With positive transverse advance, constant combined velocity meets the
-- straight quay once. Its lateral intercept must lie within the landing band.
def passes (s : State) : Landing → Prop
  | .a => 0 < s.advance ∧ s.nearA < s.intercept ∧ s.intercept < s.farA
  | .b => 0 < s.advance ∧ s.nearB < s.intercept ∧ s.intercept < s.farB
  | .c => 0 < s.advance ∧ s.nearC < s.intercept ∧ s.intercept < s.farC
  | .d => 0 < s.advance ∧ s.nearD < s.intercept ∧ s.intercept < s.farD

instance (s : State) (l : Landing) : Decidable (passes s l) := by
  cases l <;> simp only [passes] <;> infer_instance

end QuayCurrent
