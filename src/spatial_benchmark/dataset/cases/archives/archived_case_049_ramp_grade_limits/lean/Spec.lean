import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun option =>
    let i := read[12+option]!.toNat
    let h := read[4+i]!
    let w := read[8+i]!
    if read[0]!*w < read[1]!*h ∧ read[3]!*h < read[2]!*w then 1 else 0

end Survey
