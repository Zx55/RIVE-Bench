import SpatialProofs

namespace ThroughPanels

inductive Stud | a | b | c | d

structure State where
  nearA : Int
  farA : Int
  nearB : Int
  farB : Int
  nearC : Int
  farC : Int
  nearD : Int
  farD : Int

-- Each margin is the minimum over both slab faces and all four projected
-- sign corners. Their interior affine image lies in the same open rectangle.
def passes (s : State) : Stud → Prop
  | .a => 0 < s.nearA ∧ 0 < s.farA
  | .b => 0 < s.nearB ∧ 0 < s.farB
  | .c => 0 < s.nearC ∧ 0 < s.farC
  | .d => 0 < s.nearD ∧ 0 < s.farD

instance (s : State) (l : Stud) : Decidable (passes s l) := by
  cases l <;> simp only [passes] <;> infer_instance

end ThroughPanels
