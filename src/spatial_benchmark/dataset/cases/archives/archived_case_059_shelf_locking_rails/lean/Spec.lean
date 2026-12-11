import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let j := 6+4*i
    if r[j]! < r[4]! - r[0]! ∧ r[4]! + r[1]! < r[j+1]! ∧
       r[j+2]! < r[5]! - r[2]! ∧ r[5]! + r[3]! < r[j+3]! then 1 else 0

end Survey
