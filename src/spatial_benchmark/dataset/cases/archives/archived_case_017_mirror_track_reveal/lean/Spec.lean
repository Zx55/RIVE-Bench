import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def entireWalk (s : List Int) (i : Nat) : Bool :=
  let virtualX := 2*s[1]! - s[2]!
  let railX := s[0]!
  let span := virtualX-railX
  let hit (x y : Int) := y*(virtualX-x) + s[3]!*(x-railX)
  let lo := s[i]!
  let hi := s[i+1]!
  decide (
    s[4]!*span < hit s[1]! lo ∧ hit s[1]! hi < s[5]!*span ∧
    (hit s[6]! hi < s[7]!*span ∨ s[8]!*span < hit s[6]! lo))

def verdicts (s : List Int) : List Int :=
  [9,11,13,15].map fun i => if entireWalk s i then 1 else 0

end Survey
