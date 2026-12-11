import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let forward := ((List.range 4).map fun i => r[i]!).sum
  let reverse := ((List.range 4).map fun i => r[4+i]!).sum
  (List.range 4).map fun i =>
    if (r[8+i]!+forward-reverse)%6 = r[12+i]! then 1 else 0

end Survey
