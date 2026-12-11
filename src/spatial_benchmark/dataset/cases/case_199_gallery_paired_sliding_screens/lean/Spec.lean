import SpatialProofs

namespace Survey

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let a := r[1+4*i]!
    let b := r[2+4*i]!
    let c := if r[0]! = 1 then 100-r[4+4*i]! else r[3+4*i]!
    let d := if r[0]! = 1 then 100-r[3+4*i]! else r[4+4*i]!
    if min (min b d) 100 < max (max a c) 0 then 1 else 0

inductive Choice where
  | a | b | c | d

structure State where
  a : Int
  b : Int
  c : Int
  d : Int

/-- A negative overlap length separates the two closed time intervals. -/
def passes (state : State) (choice : Choice) : Prop :=
  match choice with
  | .a => state.a < 0
  | .b => state.b < 0
  | .c => state.c < 0
  | .d => state.d < 0

instance (state : State) (choice : Choice) : Decidable (passes state choice) := by
  cases choice <;> unfold passes <;> infer_instance

end Survey
