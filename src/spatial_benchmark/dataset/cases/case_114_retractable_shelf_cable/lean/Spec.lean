import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let run := r[11]! + r[12]! + r[13]!
  (List.range 4).map fun i =>
    let span : Int := if r[i]! = (0 : Int) then r[4]! else r[5]!
    if span*r[6]! + run < r[7+i]! then 1 else 0

end Survey
