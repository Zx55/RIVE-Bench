import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let a := s[0]! == 1
  let touch := s[1]! == 0
  let propIsC := s[2]! == 1
  [a || touch, !a || touch, !propIsC, propIsC].map fun verdict => if verdict then 1 else 0

end Survey
