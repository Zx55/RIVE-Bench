import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def whole (offset a b c d : Int) : Bool := decide (-6 + offset < a ∧ b < 6 + offset ∧ 2 < c ∧ d < 14)

def verdicts (s : List Int) : List Int :=
  let r := s[0]!
  [whole r (-4) 0 3 6, whole r 2 8 4 8, whole r (-1) 2 10 16, whole r 8 12 8 13].map fun v => if v then 1 else 0

end Survey
