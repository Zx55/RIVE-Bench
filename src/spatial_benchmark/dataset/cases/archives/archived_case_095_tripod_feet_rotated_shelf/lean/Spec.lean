import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def candidate (s : List Int) (x y : Int) : Bool :=
  let span := s[0]!
  let offset := s[1]!
  let turn := s[2]!
  let right := s[3]!
  let top := s[4]!
  if turn = 0 then
    decide (0 < x ∧ x + span < right ∧ 0 < y ∧ y + offset < top)
  else
    decide (0 < x - offset ∧ x < right ∧ 0 < y ∧ y + span < top)

def verdicts (s : List Int) : List Int :=
  [candidate s s[5]! s[6]!, candidate s s[7]! s[8]!, candidate s s[9]! s[10]!, candidate s s[11]! s[12]!].map (fun allowed => if allowed then 1 else 0)

end Survey
