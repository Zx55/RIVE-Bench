import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let direction : Int := if r[5]! = 1 then -1 else 1
  let phase := direction * r[0]! * r[1]! * r[3]!
  let pitch := r[2]! * r[4]!
  let slots := [r[6]!, r[7]!, r[8]!]
  (List.range 4).map fun i =>
    if slots.any (fun slot => ((r[9+i]! - slot) * pitch - phase) % (8 * pitch) = 0) then 1 else 0

end Survey
