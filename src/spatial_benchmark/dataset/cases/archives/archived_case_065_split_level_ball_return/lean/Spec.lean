import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun i =>
    if read[i*3]! = 1 ∧ read[i*3+1]! = 1 ∧ read[i*3+2]! = 1 ∧ (i ≠ 2 ∨ read[12]! = 1) then 1 else 0

end Survey
