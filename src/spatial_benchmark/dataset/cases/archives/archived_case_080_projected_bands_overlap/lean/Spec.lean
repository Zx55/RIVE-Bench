import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def appears (s : List Int) (i : Nat) : Bool :=
  let x := s[i]!
  let y := s[i+1]!
  let g := s[0]!-x
  let h := s[3]!-x
  let a := (s[1]!-y)*h
  let b := (s[2]!-y)*h
  let c := (s[4]!-y)*g
  let d := (s[5]!-y)*g
  decide (0 < g ∧ 0 < h ∧ b-a < d-c ∧ max a c < min b d)

def verdicts (s : List Int) : List Int :=
  [6,8,10,12].map fun i => if appears s i then 1 else 0

end Survey
