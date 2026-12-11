import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let side : Int := if i < 2 then -1 else 1
    if r[0]! = side ∧ r[1+i]! = 1 then 1 else 0

end Survey
