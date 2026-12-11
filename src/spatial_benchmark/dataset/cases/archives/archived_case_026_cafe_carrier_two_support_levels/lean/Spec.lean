import SpatialProofs

namespace Survey

/-- Both 40 mm feet must clear their complete 125 mm slot at each end. -/
def runnerFits (runner slot : Int) : Bool :=
  decide (2 * (runner - slot).natAbs + 40 < 125)

def lowerFrom (world : List Int) (basket : Nat) : Bool :=
  let n := 4 + 6 * basket
  runnerFits world[0]! world[n]! &&
    runnerFits world[1]! world[n+1]! &&
    runnerFits world[0]! world[n+2]! &&
    runnerFits world[1]! world[n+3]!

def metricMargin (world : List Int) (basket : Nat) : Int :=
  let n := 4 + 6 * basket
  let support := if lowerFrom world basket then world[n+5]! else world[n+4]!
  support + world[2]! - world[3]!

def metricVerdicts (world : List Int) : List Int :=
  (List.range 4).map fun basket => if 0 < metricMargin world basket then 1 else 0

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
