import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fits (read : List Int) (lane : Nat) : Bool :=
  let span := read[lane]!
  let near := read[lane + 4]!
  let rise := read[lane + 8]! - near
  let ob := read[lane + 12]!
  let stock := read[16]!
  let undersideHalfUnits := read[17]!
  -- At a fixed crossbar coordinate, the normal offset gives a vertical drop
  -- of offset * stock / span. Both sides are scaled by twice the span.
  let clears (x2 : Int) :=
    decide (2 * near * span + rise * x2 - undersideHalfUnits * stock ≥ 2 * (ob + 1) * span)
  (span * span + rise * rise == stock * stock) && clears 11 && clears 13

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun lane => if fits read lane then 1 else 0

end Survey
