import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let x := r[4+3*i]!
    let y := r[5+3*i]!
    let rr := x*x + y*y
    let lo := r[2]!
    let hi := r[3]!
    if lo*lo < rr ∧ rr < hi*hi ∧ r[0]!*y > r[1]!*x ∧ x > 0 ∧ r[6+3*i]! = 0
      then 1 else 0

end Survey
