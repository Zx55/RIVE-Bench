import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def candidate (s : List Int) (level branch rail : Int) : Bool :=
  let east := s[0]!
  let west := s[1]!
  let rim := s[2]!
  let datum := s[3]!
  let selector := s[4]!
  let receiving := level + datum
  let supply := if branch = selector then east else west
  decide (receiving < supply ∧ rail + receiving < rim)

def verdicts (s : List Int) : List Int :=
  [candidate s s[5]! s[6]! s[7]!, candidate s s[8]! s[9]! s[10]!, candidate s s[11]! s[12]! s[13]!, candidate s s[14]! s[15]! s[16]!].map (fun allowed => if allowed then 1 else 0)

end Survey
