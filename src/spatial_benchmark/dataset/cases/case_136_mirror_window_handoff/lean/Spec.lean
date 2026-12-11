import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def covers (s : List Int) (i : Nat) : Bool :=
  let x := s[i]!
  let lo := s[i+1]!
  let hi := s[i+2]!
  let a := s[0]!*(17+x)
  let b := s[1]!*(17+x)
  let c := s[2]!*(15-x)
  let d := s[3]!*(15-x)
  decide (a < 9*lo ∧ 9*hi < b ∨ c < 7*lo ∧ 7*hi < d ∨ 9*c < 7*b ∧ a < 9*lo ∧ 7*hi < d)

def verdicts (s : List Int) : List Int :=
  [4,7,10,13].map fun i => if covers s i then 1 else 0

end Survey
