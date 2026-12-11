import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let v := 7 + 6*i
    if r[v]! = r[4]! - r[0]! ∧ r[v+1]! = r[5]! + r[1]! ∧
       r[v+2]! = r[4]! - r[2]! ∧ r[v+3]! = r[5]! + r[3]! ∧
       r[v+4]! > r[6]! ∧ r[v+5]! > r[6]! then 1 else 0

end Survey
