import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def strike (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let aim := s[5+i]!
  let sign : Rat := if aim < 0 then -1 else 1
  let reg := if aim == 1 || aim == -1 then 13 else 17
  let air := sign * q reg / q (reg+1)
  let water := sign * q (reg+2) / q (reg+3)
  let hit (depth : Rat) := q (1+i) + q 0 * air + (depth - q 0) * water
  decide (q 9 < hit 9 ∧ hit 9 < q 10 ∧ q 11 < hit 12 ∧ hit 12 < q 12)

def verdicts (s : List Int) : List Int :=
  [0,1,2,3].map fun i => if strike s i then 1 else 0

end Survey
