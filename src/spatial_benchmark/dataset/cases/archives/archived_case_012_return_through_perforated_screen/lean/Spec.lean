import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let e := (q (i+0))
  let f := (q (i+1))
  let t := 2 / (q 12)
  let going := (1-t)*e + t*f
  let coming := t*e + (1-t)*f
  let hit := (e+f)/2
  let openSlot (y : Rat) := ((q 0) < y ∧ y < (q 1)) ∨ ((q 2) < y ∧ y < (q 3))
  decide (openSlot going ∧ openSlot coming ∧ (q 13) < hit ∧ hit < (q 14))

def verdicts (s : List Int) : List Int :=
  [4, 6, 8, 10].map fun i => if accepts s i then 1 else 0

end Survey
