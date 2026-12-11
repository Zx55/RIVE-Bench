import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def verdicts (s : List Int) : List Int :=
  let target := s[4]!
  let lx := s[0]!
  let ly := s[1]!
  ([-9,-3,3,9] : List Int).map fun y =>
    let door := 4*y+target
    let a := 6*(y+target)-36
    let b := (12-lx)*y+lx*target-12*ly
    if 5*s[2]! < door ∧ door < 5*s[3]! ∧ 0 < a*b then 1 else 0

end Survey
