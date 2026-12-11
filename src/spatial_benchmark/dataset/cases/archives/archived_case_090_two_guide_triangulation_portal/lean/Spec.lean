import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let p := ((q 0) - (q 1)) / 4
  let r := ((q 2) - (q 3)) / 4
  let x := ((q 3) - (q 1)) / (p-r)
  let y := (q 1) + p*x
  let hit := (q (i+0)) + (6/x) * (y - (q (i+0)))
  decide (6 < x ∧ (q 4) < hit ∧ hit < (q 5))

def verdicts (s : List Int) : List Int :=
  [6, 7, 8, 9].map fun i => if accepts s i then 1 else 0

end Survey
