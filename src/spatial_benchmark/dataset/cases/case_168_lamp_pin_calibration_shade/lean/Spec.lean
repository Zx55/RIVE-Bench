import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let m := (q 0 - q 2) / q 1
  let n := (q 3 - q 5) / q 4
  let h := (q 5 - q 2) / (m - n)
  let x := q 2 + m * h
  let cast (p : Rat) := p + (4 / h) * (x - p)
  decide (4 < h ∧ q 6 < cast (q i) ∧ cast (q (i+1)) < q 7)

def verdicts (s : List Int) : List Int :=
  [10, 8, 12, 14].map fun i => if accepts s i then 1 else 0

end Survey
