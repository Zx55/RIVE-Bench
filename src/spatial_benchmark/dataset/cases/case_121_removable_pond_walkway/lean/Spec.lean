import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def installedRearFoot (r : List Int) : Int × Int := (r[0]!, -r[1]!)

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    if (r[2+3*i]!, r[3+3*i]!) = installedRearFoot r ∧ r[4+3*i]! = 0 then 1 else 0

end Survey
