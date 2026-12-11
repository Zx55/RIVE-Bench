import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def verdicts (s : List Int) : List Int :=
  let b := s[0]!
  let m := s[1]!
  let w := s[2]!
  let d := 2*(b-m)
  let c := b*b+16-m*m
  let r := c-m*d
  let a := max (10*r-w*d) 0
  let h := 10*r+w*d
  let hit (i : Nat) :=
    let u := (s[i]!-4)*d
    let v := s[i+1]!*d-c
    let q := 100*(u*u+v*v)
    if d > 0 ∧ v < 0 ∧ a*a < q ∧ q < h*h then 1 else 0
  [hit 3, hit 5, hit 7, hit 9]

end Survey
