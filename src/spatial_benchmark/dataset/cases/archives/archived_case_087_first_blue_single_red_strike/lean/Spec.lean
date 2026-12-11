import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let rr := s[0]!
  let br := s[1]!
  let rev := s[2]! = 1
  let stop := s[3]!
  (List.range 4).map (fun j =>
    let r := 12-s[4+2*j]!
    let b0 := s[5+2*j]!
    let b := if rev ∧ b0 ≠ 0 then b0 else 12-b0
    if r*br < b*rr ∧ b*rr ≤ (r+12)*br ∧ 2*b < stop*br then 1 else 0)

end Survey
