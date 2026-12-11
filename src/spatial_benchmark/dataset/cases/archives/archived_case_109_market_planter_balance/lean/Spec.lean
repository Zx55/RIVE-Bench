import SpatialProofs

namespace MarketUrn

inductive Base | a | b | c | d

structure State where
  loadX : Int
  loadY : Int
  leftA : Int
  rightA : Int
  leftB : Int
  rightB : Int
  leftC : Int
  rightC : Int
  leftD : Int
  rightD : Int
  front : Int
  rear : Int

-- Four coplanar contacts and a vertical load admit positive reactions exactly
-- when the load center projects strictly into their rectangular hull.
def passes (s : State) : Base → Prop
  | .a => s.leftA < s.loadX ∧ s.loadX < s.rightA ∧ s.front < s.loadY ∧ s.loadY < s.rear
  | .b => s.leftB < s.loadX ∧ s.loadX < s.rightB ∧ s.front < s.loadY ∧ s.loadY < s.rear
  | .c => s.leftC < s.loadX ∧ s.loadX < s.rightC ∧ s.front < s.loadY ∧ s.loadY < s.rear
  | .d => s.leftD < s.loadX ∧ s.loadX < s.rightD ∧ s.front < s.loadY ∧ s.loadY < s.rear

instance (s : State) (b : Base) : Decidable (passes s b) := by
  cases b <;> simp only [passes] <;> infer_instance

end MarketUrn
