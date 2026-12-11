import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    if r[0]! = 45 ∧ r[1]! = 105 ∧ r[2+3*i]! = 0 ∧
      r[3+3*i]! = 0 ∧ r[4+3*i]! = 0 then 1 else 0

end Survey
