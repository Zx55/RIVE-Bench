import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def verdicts (s : List Int) : List Int :=
  let dx := s[0]!
  let dy := s[1]!
  let dz := s[2]!
  let a := s[3]!
  let b := s[4]!
  let plane := s[17]!
  let seat := s[18]!
  let width := s[19]!
  let bottom := s[20]!
  let top := s[21]!
  let eval (n : Nat) :=
    let x := s[n]!
    let y := s[n+1]!
    let z := s[n+2]!
    let d := dx*x+dy*y+dz*z
    let inside := d > 0 ∧ (a*a+b*b)*d*d >
       b*b*(dx*dx+dy*dy+dz*dz)*(x*x+y*y+z*z)
    let blocked := 0 < plane ∧ plane < x ∧
      x*seat ≤ plane*y ∧ plane*y ≤ x*(seat+width) ∧
      x*bottom ≤ plane*z ∧ plane*z ≤ x*top
    if inside ∧ ¬ blocked
    then 1 else 0
  [eval 5, eval 8, eval 11, eval 14]

end Survey
