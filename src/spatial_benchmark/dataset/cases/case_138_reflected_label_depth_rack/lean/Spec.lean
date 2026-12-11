import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def canSee (s : List Int) (i : Nat) : Bool :=
  let d := s[0]!-s[1]!
  let v := s[0]!-s[6]!
  let ty := s[4]!*d+(s[4]!-s[2]!)*v
  let tz := s[5]!*d+(s[5]!-s[3]!)*v
  let r := s[6]!*d
  let y := (s[6]!-3)*s[i]!*d+3*ty
  let z := (s[6]!-3)*s[i+1]!*d+3*tz
  decide (0 < r ∧ s[7]!*r < y ∧ y < s[8]!*r ∧ s[9]!*r < z ∧ z < s[10]!*r)

def verdicts (s : List Int) : List Int :=
  [11,13,15,17].map fun i => if canSee s i then 1 else 0

end Survey
