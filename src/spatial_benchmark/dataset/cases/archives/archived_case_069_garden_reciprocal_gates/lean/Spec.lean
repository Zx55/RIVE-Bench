import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let reached := [true, r[0]! == 1, r[1]! == 1 && r[2]! == 1, r[1]! == 1]
  (List.range 4).map fun terminal =>
    if (List.range 4).any (fun route =>
      reached[route]! && r[3+route]! == Int.ofNat terminal)
      then 1 else 0

end Survey
