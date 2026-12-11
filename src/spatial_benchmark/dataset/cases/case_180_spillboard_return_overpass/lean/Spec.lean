import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let fedA := s[0]! == 0 || s[1]! == 1
  let fedB := s[0]! == 1
  let lowEnough := decide (s[3]! < s[2]!)
  [fedA, fedB, lowEnough, true].map fun q => if q then 1 else 0

end Survey
