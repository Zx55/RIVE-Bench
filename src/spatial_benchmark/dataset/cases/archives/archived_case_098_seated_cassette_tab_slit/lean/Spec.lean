import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let seat := s[6]!
  let coord := if seat = 0 then s[i]! else seat - s[i]!
  decide (s[4]! < coord ∧ coord < s[5]!)

def verdicts (s : List Int) : List Int :=
  [3, 1, 2, 0].map fun i => if accepts s i then 1 else 0

end Survey
