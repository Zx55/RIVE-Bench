import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let x := s[i]!
  let sign := s[6]!
  decide ((x = sign * s[4]! ∨ x = sign * s[5]!) ∧ x ≠ s[7]! ∧ x ≠ s[8]!)

def verdicts (s : List Int) : List Int :=
  [0, 1, 3, 2].map fun i => if accepts s i then 1 else 0

end Survey
