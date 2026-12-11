import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    if r[1+3*i]! = r[0]! ∧ r[2+3*i]! = 1 ∧ r[3+3*i]! = 1 then 1 else 0

end Survey
