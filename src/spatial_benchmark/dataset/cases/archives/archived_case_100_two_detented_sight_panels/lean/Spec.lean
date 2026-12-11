import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let front := q i / 3 - q 6
  let far := 2 * q i / 3
  let rear := if s[11]! = 0 then far else q 11 - far
  decide (
    q 4 < front ∧ front < q 5 ∧
    ((q 7 < rear ∧ rear < q 8) ∨ (q 9 < rear ∧ rear < q 10)))

def verdicts (s : List Int) : List Int :=
  [2, 1, 0, 3].map fun i => if accepts s i then 1 else 0

end Survey
