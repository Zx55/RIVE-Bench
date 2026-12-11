import SpatialProofs

namespace Survey

/-- Bounds are left, right, near, far. Positive margin contains the full mat. -/
def rectangleMargin (roof mat : List Int) : Int :=
  min (min (mat[0]! - roof[0]!) (roof[1]! - mat[1]!))
    (min (mat[2]! - roof[2]!) (roof[3]! - mat[3]!))

def metricVerdicts (world : List Int) : List Int :=
  (List.range 4).map fun option =>
    let i := 4 + 4*option
    let mat := [world[i]!, world[i+1]!, world[i+2]!, world[i+3]!]
    if 0 < rectangleMargin (world.take 4) mat then 1 else 0

inductive Choice where
  | a | b | c | d

structure State where
  guard_a : Int
  guard_b : Int
  guard_c : Int
  guard_d : Int

def passes (state : State) (choice : Choice) : Prop :=
  0 < match choice with
  | .a => state.guard_a
  | .b => state.guard_b
  | .c => state.guard_c
  | .d => state.guard_d

instance (state : State) (choice : Choice) : Decidable (passes state choice) := by
  unfold passes
  infer_instance

end Survey
