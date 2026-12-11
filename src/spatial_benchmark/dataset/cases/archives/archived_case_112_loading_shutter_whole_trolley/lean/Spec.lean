import SpatialProofs

namespace ServiceShutter

inductive Run | a | b | c | d

structure State where
  opened : Int
  closed : Int
  noseA : Int
  noseB : Int
  noseC : Int
  noseD : Int
  transit : Int

-- The trolley continuously occupies the shutter plane from nose crossing until
-- the tail has crossed. Both endpoint inequalities certify the full interval.
def passes (s : State) : Run → Prop
  | .a => s.opened < s.noseA ∧ s.noseA + s.transit < s.closed
  | .b => s.opened < s.noseB ∧ s.noseB + s.transit < s.closed
  | .c => s.opened < s.noseC ∧ s.noseC + s.transit < s.closed
  | .d => s.opened < s.noseD ∧ s.noseD + s.transit < s.closed

instance (s : State) (r : Run) : Decidable (passes s r) := by
  cases r <;> simp only [passes] <;> infer_instance

end ServiceShutter
