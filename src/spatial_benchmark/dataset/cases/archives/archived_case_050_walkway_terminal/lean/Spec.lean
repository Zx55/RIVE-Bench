import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (read : List Int) : List Int :=
  let finish := read[1 + read[0]!.toNat]!.toNat
  (List.range 4).map fun i => if i == finish then 1 else 0

end Survey
