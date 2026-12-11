import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def tealBefore (r : List Int) (teal amber : Int) : Bool :=
  let slow := r[1]!
  let first := r[0]!
  let transfer := r[11]!
  let second := r[12]!
  if amber ≤ transfer then
    decide (teal * slow < amber * first)
  else
    decide (teal * slow < transfer * first + (amber - transfer) * second)

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let teal := r[3 + 2*i]!
    let amber := r[4 + 2*i]!
    if tealBefore r teal amber && decide (amber < r[2]!) then 1 else 0

end Survey
