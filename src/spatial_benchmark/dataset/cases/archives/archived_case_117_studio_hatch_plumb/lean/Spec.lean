import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    if 10 * (r[0]! - r[2+2*i]!).natAbs < 7 ∧
       10 * (r[1]! - r[3+2*i]!).natAbs < 7 then 1 else 0

end Survey
