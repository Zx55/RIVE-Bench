import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdictsWith (testEntry testExit : Bool) (s : List Int) : List Int :=
  let q (i : Nat) : Rat := (s[i]! : Rat)
  let k := (q 2 * q 0 - q 3 * q 1) / (q 2 + q 3)
  [10,12,14,16].map fun i =>
    let e := q i
    let t := q (i+1)
    let slope := (t-k-e)/(20+k)
    let entry := e + 4*slope
    let exit := k+e+(10+k)*slope
    let hit := (k+e)/(1-slope)-k
    let aperture (r low high : Rat) := decide (low < r ∧ r < high)
    if (!testEntry || aperture entry (q 4) (q 5)) &&
       (!testExit || aperture exit (q 6) (q 7)) &&
       aperture hit (q 8) (q 9)
    then 1 else 0

def verdicts (s : List Int) : List Int := verdictsWith true true s

end Survey
