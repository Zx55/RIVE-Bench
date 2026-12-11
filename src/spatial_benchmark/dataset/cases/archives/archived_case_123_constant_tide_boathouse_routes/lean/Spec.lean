import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let lower := max r[0]! (r[4+2*i]! + r[2]!)
    let upper := min r[1]! (r[5+2*i]! - r[3]!)
    if lower < upper then 1 else 0

end Survey
