import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def verdicts (s : List Int) : List Int :=
  let x := s[0]!
  let y := s[1]!
  let h := 8*s[2]!
  let f (i : Nat) :=
    if x*s[i]! + y*s[i+2]! < h ∧ h < x*s[i+1]! + y*s[i+3]! then 1 else 0
  [f 3, f 7, f 11, f 15]

end Survey
