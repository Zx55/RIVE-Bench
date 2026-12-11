import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def clears (cut a b : Int) : Bool := decide (a*a + b*b < cut*cut)

def verdicts (s : List Int) : List Int :=
  let cut := s[0]!
  [clears cut 6 6, clears cut 9 9, clears cut 11 2, clears cut 4 5].map fun v => if v then 1 else 0

end Survey
