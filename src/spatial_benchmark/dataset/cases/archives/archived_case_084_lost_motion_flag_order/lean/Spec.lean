import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let f := s[0]!
  let d := s[1]!
  let l := s[2]!
  (List.range 4).map (fun j =>
    let t := l*f + 2*s[5+j]!*d
    if s[3]!*f < t ∧ t < s[4]!*f then 1 else 0)

end Survey
