import SpatialProofs

namespace Survey

def clears (r : List Int) (eye : Int) (gate : Nat) : Bool :=
  let dx := r[0]! - r[2]!
  let x := r[gate]!
  let lo := r[gate+1]!
  let hi := r[gate+2]!
  let atFace := fun face => eye * dx + (face - r[2]!) * (r[1]! - eye)
  decide (r[2]! < x - 7 ∧ x + 7 < r[0]! ∧
    lo * dx < atFace (x - 7) ∧ atFace (x - 7) < hi * dx ∧
    lo * dx < atFace (x + 7) ∧ atFace (x + 7) < hi * dx)

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i => if clears r r[9+i]! 3 && clears r r[9+i]! 6 then 1 else 0

inductive Choice where
  | a | b | c | d

structure State where
  a_g1_front_lo : Int
  a_g1_front_hi : Int
  a_g1_back_lo : Int
  a_g1_back_hi : Int
  a_g2_front_lo : Int
  a_g2_front_hi : Int
  a_g2_back_lo : Int
  a_g2_back_hi : Int
  b_g1_front_lo : Int
  b_g1_front_hi : Int
  b_g1_back_lo : Int
  b_g1_back_hi : Int
  b_g2_front_lo : Int
  b_g2_front_hi : Int
  b_g2_back_lo : Int
  b_g2_back_hi : Int
  c_g1_front_lo : Int
  c_g1_front_hi : Int
  c_g1_back_lo : Int
  c_g1_back_hi : Int
  c_g2_front_lo : Int
  c_g2_front_hi : Int
  c_g2_back_lo : Int
  c_g2_back_hi : Int
  d_g1_front_lo : Int
  d_g1_front_hi : Int
  d_g1_back_lo : Int
  d_g1_back_hi : Int
  d_g2_front_lo : Int
  d_g2_front_hi : Int
  d_g2_back_lo : Int
  d_g2_back_hi : Int

/-- Both jamb margins are positive at both faces of each wall slab. -/
def passes (state : State) (choice : Choice) : Prop :=
  match choice with
  | .a => 0 < state.a_g1_front_lo ∧ 0 < state.a_g1_front_hi ∧ 0 < state.a_g1_back_lo ∧
      0 < state.a_g1_back_hi ∧ 0 < state.a_g2_front_lo ∧ 0 < state.a_g2_front_hi ∧
      0 < state.a_g2_back_lo ∧ 0 < state.a_g2_back_hi
  | .b => 0 < state.b_g1_front_lo ∧ 0 < state.b_g1_front_hi ∧ 0 < state.b_g1_back_lo ∧
      0 < state.b_g1_back_hi ∧ 0 < state.b_g2_front_lo ∧ 0 < state.b_g2_front_hi ∧
      0 < state.b_g2_back_lo ∧ 0 < state.b_g2_back_hi
  | .c => 0 < state.c_g1_front_lo ∧ 0 < state.c_g1_front_hi ∧ 0 < state.c_g1_back_lo ∧
      0 < state.c_g1_back_hi ∧ 0 < state.c_g2_front_lo ∧ 0 < state.c_g2_front_hi ∧
      0 < state.c_g2_back_lo ∧ 0 < state.c_g2_back_hi
  | .d => 0 < state.d_g1_front_lo ∧ 0 < state.d_g1_front_hi ∧ 0 < state.d_g1_back_lo ∧
      0 < state.d_g1_back_hi ∧ 0 < state.d_g2_front_lo ∧ 0 < state.d_g2_front_hi ∧
      0 < state.d_g2_back_lo ∧ 0 < state.d_g2_back_hi

instance (state : State) (choice : Choice) : Decidable (passes state choice) := by
  cases choice <;> unfold passes <;> infer_instance

end Survey
