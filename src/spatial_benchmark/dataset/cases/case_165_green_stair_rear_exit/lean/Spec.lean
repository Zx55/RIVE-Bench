import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let t := if s[0]! < 0 then q 1 else q 2
  let stop := t + q 3 * q i
  let nearLo := (2 * stop + q 12) / 3
  let nearHi := (2 * stop + q 13) / 3
  let farLo := (stop + 2 * q 12) / 3
  let farHi := (stop + 2 * q 13) / 3
  decide (q 8 < nearLo ∧ nearLo ≤ nearHi ∧ nearHi < q 9 ∧
    q 10 < farLo ∧ farLo ≤ farHi ∧ farHi < q 11)

def verdicts (s : List Int) : List Int :=
  [4, 5, 6, 7].map fun i => if accepts s i then 1 else 0

end Survey
