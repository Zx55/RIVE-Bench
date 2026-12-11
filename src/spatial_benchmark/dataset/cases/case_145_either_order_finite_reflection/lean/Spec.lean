import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let x := (q (i+0))
  let y := (q (i+1))
  let dx := 16 - (q 0) - x
  let dy := 16 - (q 1) - y
  let t := (8-x)/dx
  let u := (8-y)/dy
  let vy := y+t*dy
  let hx := x+u*dx
  let (a,b) := if t < u then (vy,16-hx) else (16-vy,hx)
  decide (t ≠ u ∧ (q 2) < a ∧ a < (q 3) ∧ (q 4) < b ∧ b < (q 5))

def verdicts (s : List Int) : List Int :=
  [6, 8, 10, 12].map fun i => if accepts s i then 1 else 0

end Survey
