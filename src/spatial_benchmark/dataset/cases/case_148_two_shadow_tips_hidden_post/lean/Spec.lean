import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let a := 8 / (q 0)
  let b := 6 / ((q 1) - 12)
  let x := (b*(q 1) - 8)/(b-a)
  let z := 8-a*x
  let f := (q 2) + (q 3)*(x-(q 2))/((q 3)-z)
  let (u,v) := if x < f then (x,f) else (f,x)
  decide (u < (q (i+0)) ∧ (q (i+1)) < v)

def verdicts (s : List Int) : List Int :=
  [4, 6, 8, 10].map fun i => if accepts s i then 1 else 0

end Survey
