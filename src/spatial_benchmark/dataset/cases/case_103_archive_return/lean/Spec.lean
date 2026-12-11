import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def verdicts (state : List Int) : List Int :=
  let p := state[0]!
  let q := state[1]!
  let r := state[2]!
  let s := state[3]!
  let d := q - p - s + r
  let xn := r - p
  let yn := p*d + (q-p)*xn
  let den := 7*d + xn
  ([2,6,14,18] : List Int).map fun y =>
    let door := y*den + 6*(yn-y*d)
    let shelf := y*den + 4*(yn-y*d)
    if d > 0 ∧ state[4]!*den < door ∧ door < state[5]!*den ∧
       (shelf < state[6]!*den ∨ state[7]!*den < shelf)
    then 1 else 0

end Survey
