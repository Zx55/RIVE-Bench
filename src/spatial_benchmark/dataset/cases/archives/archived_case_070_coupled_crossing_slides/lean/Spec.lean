import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

-- The minimum of the quadratic distance is at the clamped vertex.
-- The parameter and displacements are doubled to retain exact half ticks.
def apart (sense travel radius u v : Int) : Int :=
  let twice := min (2*travel) (max 0 (u-sense*v))
  let x := twice-2*u
  let y := 2*v+sense*twice
  if x*x + y*y > 4*radius*radius then 1 else 0

def verdicts (s : List Int) : List Int :=
  (List.range 4).map fun i =>
    apart s[0]! s[1]! (s[2]!+s[3]!) s[4+2*i]! s[5+2*i]!

end Survey
