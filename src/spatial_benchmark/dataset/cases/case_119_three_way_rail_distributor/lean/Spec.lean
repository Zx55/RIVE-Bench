import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (read : List Int) : List Int :=
  let selected := if read[0]! = read[1]! then 0 else 1
  let lower := if read[2]! = 1 then 3 else 0
  let bins := [read[3+selected]!, read[5]!, read[3+lower]!]
  (List.range 4).map fun n =>
    if bins.contains (Int.ofNat n) then 1 else 0

end Survey
