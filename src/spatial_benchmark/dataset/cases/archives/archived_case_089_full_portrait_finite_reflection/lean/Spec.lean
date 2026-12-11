import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let a := ((q (i+2)) * (q 0) + (q 1) * (q (i+0))) / ((q (i+2)) + (q 1))
  let b := ((q (i+2)) * (q 0) + (q 1) * (q (i+1))) / ((q (i+2)) + (q 1))
  decide ((q 2) < a ∧ b < (q 3))

def verdicts (s : List Int) : List Int :=
  [4, 7, 10, 13].map fun i => if accepts s i then 1 else 0

end Survey
