import SpatialProofs

namespace RampCart

inductive Base | a | b | c | d

structure State where
  projection : Int
  leftA : Int
  rightA : Int
  leftB : Int
  rightB : Int
  leftC : Int
  rightC : Int
  leftD : Int
  rightD : Int

-- The projected gravity line must fall between both compressive reaction lines.
def passes (s : State) : Base → Prop
  | .a => s.leftA < s.projection ∧ s.projection < s.rightA
  | .b => s.leftB < s.projection ∧ s.projection < s.rightB
  | .c => s.leftC < s.projection ∧ s.projection < s.rightC
  | .d => s.leftD < s.projection ∧ s.projection < s.rightD

instance (s : State) (k : Base) : Decidable (passes s k) := by
  cases k <;> simp only [passes] <;> infer_instance

end RampCart
