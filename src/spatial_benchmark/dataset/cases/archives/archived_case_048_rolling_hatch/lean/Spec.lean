import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def clashes (read : List Int) (option : Nat) : Prop :=
  let x := read[3+option]!
  let y := read[7+option]!
  let z := read[11+option]!
  0 ≤ x ∧ x ≤ read[0]! ∧ 0 ≤ read[2]! * y ∧ 0 ≤ z ∧
    y * y + z * z ≤ read[1]! * read[1]!

instance (read : List Int) (option : Nat) : Decidable (clashes read option) := by
  unfold clashes
  infer_instance

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun i => if clashes read i then 0 else 1

end Survey
