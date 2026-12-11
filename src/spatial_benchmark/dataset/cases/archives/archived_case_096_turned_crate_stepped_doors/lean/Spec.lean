import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def candidate (s : List Int) (w f r : Int) : Bool :=
  let long := s[0]!
  let short := s[1]!
  let turn := s[2]!
  let a := if turn = 0 then long else short
  let b := if turn = 0 then short else long
  decide (a < w ∧ b + f < r)

def verdicts (s : List Int) : List Int :=
  [candidate s s[3]! s[4]! s[5]!, candidate s s[6]! s[7]! s[8]!, candidate s s[9]! s[10]! s[11]!, candidate s s[12]! s[13]! s[14]!].map (fun allowed => if allowed then 1 else 0)

end Survey
