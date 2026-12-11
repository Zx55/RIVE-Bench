import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def verdicts (s : List Int) : List Int :=
  let value (i eye : Int) :=
    let lo := s[i.toNat]!
    let hi := s[(i+1).toNat]!
    if 2*lo < eye+s[0]! ∧ eye+s[0]! < 2*hi then 1 else 0
  [value 1 1, value 3 4, value 5 7, value 7 10]

end Survey
