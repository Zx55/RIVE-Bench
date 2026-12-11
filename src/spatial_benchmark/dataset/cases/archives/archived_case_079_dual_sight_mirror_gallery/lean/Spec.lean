import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def clears (s : List Int) (y : Int) : Bool :=
  let tx := s[1]!
  let q := (tx-3)*y + 6*s[0]!
  decide (s[2]!*tx < q ∧ q < s[3]!*tx ∨ s[4]!*tx < q ∧ q < s[5]!*tx)

def verdicts (s : List Int) : List Int :=
  [6,7,8,9].map fun i => if clears s s[i]! then 1 else 0

end Survey
