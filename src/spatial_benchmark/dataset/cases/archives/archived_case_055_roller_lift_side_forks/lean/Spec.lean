import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let lift := r[0]! / r[1]!
  let a := r[2]! + lift
  let b := r[3]! - lift*r[5]!/r[4]!
  (List.range 4).map fun i =>
    if r[6+2*i]! < a ∧ r[7+2*i]! < b then 1 else 0

end Survey
