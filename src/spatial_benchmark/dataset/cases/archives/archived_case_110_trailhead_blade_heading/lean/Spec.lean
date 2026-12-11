import SpatialProofs

namespace TrailBlade

inductive Mouth | a | b | c | d

structure State where
  lowA : Int
  highA : Int
  forwardA : Int
  lowB : Int
  highB : Int
  forwardB : Int
  lowC : Int
  highC : Int
  forwardC : Int
  lowD : Int
  highD : Int
  forwardD : Int

-- Two oriented edges of a finite gate bound the ray, on its positive half-line.
def passes (s : State) : Mouth → Prop
  | .a => 0 < s.lowA ∧ 0 < s.highA ∧ 0 < s.forwardA
  | .b => 0 < s.lowB ∧ 0 < s.highB ∧ 0 < s.forwardB
  | .c => 0 < s.lowC ∧ 0 < s.highC ∧ 0 < s.forwardC
  | .d => 0 < s.lowD ∧ 0 < s.highD ∧ 0 < s.forwardD

instance (s : State) (m : Mouth) : Decidable (passes s m) := by
  cases m <;> simp only [passes] <;> infer_instance

end TrailBlade
