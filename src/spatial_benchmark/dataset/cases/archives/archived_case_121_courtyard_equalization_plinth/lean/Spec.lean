import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let left := r[0]! * r[1]!
  let right := r[2]! * r[3]!
  let vol := left * r[4]! + right * r[5]!
  let area := left + right
  (List.range 4).map fun i =>
    if r[6]! * area < vol ∧ r[7+i]! * area < vol then 1 else 0

end Survey
