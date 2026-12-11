import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def verdicts (s : List Int) : List Int :=
  let q := s[4]!*s[4]!
  let sees (i : Nat) :=
    let x := s[i]!
    let y := s[i+1]!
    if q < s[0]!*x+s[1]!*y ∧ q < s[2]!*x+s[3]!*y then 1 else 0
  [sees 5,sees 7,sees 9,sees 11]

end Survey
