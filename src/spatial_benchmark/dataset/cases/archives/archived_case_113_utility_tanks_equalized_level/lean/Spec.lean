import SpatialProofs

namespace UtilityTank

inductive Band | a | b | c | d

structure State where
  level : Int
  received : Int
  aboveA : Int
  belowA : Int
  aboveB : Int
  belowB : Int
  aboveC : Int
  belowC : Int
  aboveD : Int
  belowD : Int

-- Once the connected vented pair levels, its shared height falls in one color strip.
def passes (s : State) : Band → Prop
  | .a => 0 < s.aboveA ∧ 0 < s.belowA
  | .b => 0 < s.aboveB ∧ 0 < s.belowB
  | .c => 0 < s.aboveC ∧ 0 < s.belowC
  | .d => 0 < s.aboveD ∧ 0 < s.belowD

instance (s : State) (b : Band) : Decidable (passes s b) := by
  cases b <;> simp only [passes] <;> infer_instance

end UtilityTank
