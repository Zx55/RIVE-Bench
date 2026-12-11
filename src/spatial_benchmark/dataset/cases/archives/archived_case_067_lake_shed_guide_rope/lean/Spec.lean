import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun i =>
    if read[3*i+3]! = 1 ∧ read[3*i+1]! + read[3*i+2]! ≤ read[0]! then 1 else 0

end Survey
