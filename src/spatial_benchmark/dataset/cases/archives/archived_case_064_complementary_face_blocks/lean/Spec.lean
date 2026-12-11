import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let j := if r[8]! = 0 then i else if i%2 = 0 then i+1 else i-1
    if r[9+i]! < r[i]! - r[4+j]! then 1 else 0

end Survey
