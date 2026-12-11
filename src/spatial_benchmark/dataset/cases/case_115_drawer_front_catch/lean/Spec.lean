import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let tip := r[11+i]!
    let envelope := r[7+i]!
    let width := r[3+i]!
    let shift := r[17+i]!
    if r[0]! < tip-envelope ∧ tip+envelope < r[1]! ∧ width < r[2]! ∧
      2 * r[15]! < 2 * shift - width ∧ 2 * shift + width < 2 * r[16]! then 1 else 0

end Survey
