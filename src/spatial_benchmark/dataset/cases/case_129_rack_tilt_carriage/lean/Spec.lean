import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

abbrev belowRadical (s n : Int) : Prop :=
  s ≤ 0 ∨ s*s < n

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let teeth := 48*r[0]!
    let reach := r[1]!
    let travel := r[2]!
    let gauge := r[3]!
    let station := r[4+i]! - 12
    let first := teeth / 12
    let square := reach*reach - gauge*gauge
    if reach = 2*gauge ∧
       belowRadical (first-station) square ∧
       ((2*travel = teeth ∧ belowRadical (station-5*first) square) ∨
        (4*travel = teeth ∧ station ≤ travel)) then 1 else 0

end Survey
