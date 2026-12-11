import SpatialProofs

namespace Terrace

inductive Spot | a | b | c | d

structure State where
  quadrantA : Int
  arcA : Int
  homeA : Int
  stopA : Int
  quadrantB : Int
  arcB : Int
  homeB : Int
  stopB : Int
  quadrantC : Int
  arcC : Int
  homeC : Int
  stopC : Int
  quadrantD : Int
  arcD : Int
  homeD : Int
  stopD : Int
  vertical : Int

-- Within the active quadrant, a circular radial bound covers the whole
-- capsule sweep. Outside that quadrant the closest position occurs on one
-- of its two boundary rays. All three quantities are squared distances
-- less the squared sum of radii.
def passes (s : State) (p : Spot) : Prop :=
  let (q,a,h,t) := match p with
    | .a => (s.quadrantA, s.arcA, s.homeA, s.stopA)
    | .b => (s.quadrantB, s.arcB, s.homeB, s.stopB)
    | .c => (s.quadrantC, s.arcC, s.homeC, s.stopC)
    | .d => (s.quadrantD, s.arcD, s.homeD, s.stopD)
  s.vertical ≤ 0 ∨ ((0 ≤ q ∧ 0 < a) ∨ (q < 0 ∧ 0 < h ∧ 0 < t))

instance (s : State) (p : Spot) : Decidable (passes s p) := by
  cases p <;> simp only [passes] <;> infer_instance

end Terrace
