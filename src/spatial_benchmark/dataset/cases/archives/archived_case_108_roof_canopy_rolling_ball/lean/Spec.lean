import SpatialProofs

namespace Canopy

inductive Gutter | a | b | c | d

structure State where
  riseX : Int
  riseY : Int
  nearWest : Int
  farWest : Int
  nearNorth : Int
  farNorth : Int
  nearEast : Int
  farEast : Int
  nearSouth : Int
  farSouth : Int

-- Near and far chart coordinates are multiplied by the positive component
-- of the descent velocity toward the tested edge. Thus both must be positive
-- to hit the edge interior before a neighboring edge.
def passes (s : State) : Gutter → Prop
  | .a => 0 < s.riseX ∧ 0 < s.nearWest ∧ 0 < s.farWest
  | .b => s.riseY < 0 ∧ 0 < s.nearNorth ∧ 0 < s.farNorth
  | .c => s.riseX < 0 ∧ 0 < s.nearEast ∧ 0 < s.farEast
  | .d => 0 < s.riseY ∧ 0 < s.nearSouth ∧ 0 < s.farSouth

instance (s : State) (g : Gutter) : Decidable (passes s g) := by
  cases g <;> simp only [passes] <;> infer_instance

end Canopy
