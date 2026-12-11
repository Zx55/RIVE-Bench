import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let reach := r[0]!
    let hose := r[1]!
    let x := r[2+2*i]! - 15
    let y := r[3+2*i]! - 20
    if x ≤ 0 ∧ y ≤ 0 then
      if reach < hose ∧ x*x + y*y < (hose-reach)*(hose-reach) then 1 else 0
    else if
      max ((reach-x)*(reach-x) + y*y) (x*x + (reach-y)*(reach-y)) < hose*hose
      then 1
      else 0

end Survey
