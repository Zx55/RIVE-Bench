import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let a := q 1 - q 0
  let b := (q 5 - q 4) / 2
  let x := (q 4 - q 0) / (a - b)
  let y := q 0 + a * x
  let z := q 2 + (q 3 - q 2) * x
  let ey := q i
  let ez := q (i + 1)
  let wallY := ey + (2 / x) * (y - ey)
  let wallZ := ez + (2 / x) * (z - ez)
  decide (
    2 < x ∧ z = q 6 + (q 7 - q 6) * x / 2 ∧
    q 8 < wallY ∧ wallY < q 9 ∧ q 10 < wallZ ∧ wallZ < q 11)

def verdicts (s : List Int) : List Int :=
  [12, 14, 16, 18].map fun i => if accepts s i then 1 else 0

end Survey
