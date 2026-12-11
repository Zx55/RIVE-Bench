import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let e := (q (i+0))
  let a := 2*(q 0)+(q 4)-2*e
  let b := 2*(q 1)+(q 5)-2*e
  let c := ((q 2)+2*(q 6)-e)/2
  let d := ((q 3)+2*(q 7)-e)/2
  let neg (x y : Rat) := if x < y then x else y
  let pos (x y : Rat) := if x < y then y else x
  let common := neg (q 9) (neg b d) - pos (q 8) (pos a c)
  decide (((q 9)-(q 8))/2 < common)

def verdicts (s : List Int) : List Int :=
  [10, 11, 12, 13].map fun i => if accepts s i then 1 else 0

end Survey
