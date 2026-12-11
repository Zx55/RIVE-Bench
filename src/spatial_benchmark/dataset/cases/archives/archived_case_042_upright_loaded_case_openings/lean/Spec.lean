import SpatialProofs

namespace Survey

/-- The passage is prismatic to the narrower, nested rear liner. The input lists
    contain the actual opening dimensions at both faces in millimetres. -/
def metricVerdicts (world : List Int) : List Int :=
  (List.range 4).map fun option =>
    let i := 2 + 4*option
    if world[0]! < world[i]! ∧ world[1]! < world[i+1]! ∧
       world[0]! < world[i+2]! ∧ world[1]! < world[i+3]! then 1 else 0

inductive Choice where
  | a | b | c | d

structure State where
  a_front_width : Int
  a_front_height : Int
  a_rear_width : Int
  a_rear_height : Int
  b_front_width : Int
  b_front_height : Int
  b_rear_width : Int
  b_rear_height : Int
  c_front_width : Int
  c_front_height : Int
  c_rear_width : Int
  c_rear_height : Int
  d_front_width : Int
  d_front_height : Int
  d_rear_width : Int
  d_rear_height : Int

/-- A feasible straight move of the case clears the width and height at both faces. -/
def passes (state : State) (choice : Choice) : Prop :=
  match choice with
  | .a => 0 < state.a_front_width ∧ 0 < state.a_front_height ∧ 0 < state.a_rear_width ∧ 0 < state.a_rear_height
  | .b => 0 < state.b_front_width ∧ 0 < state.b_front_height ∧ 0 < state.b_rear_width ∧ 0 < state.b_rear_height
  | .c => 0 < state.c_front_width ∧ 0 < state.c_front_height ∧ 0 < state.c_rear_width ∧ 0 < state.c_rear_height
  | .d => 0 < state.d_front_width ∧ 0 < state.d_front_height ∧ 0 < state.d_rear_width ∧ 0 < state.d_rear_height

instance (state : State) (choice : Choice) : Decidable (passes state choice) := by
  cases choice <;> unfold passes <;> infer_instance

end Survey
