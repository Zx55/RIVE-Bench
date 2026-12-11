import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let e := (q (i+0))
  let a := 3 * (q 0) - 2*e
  let b := 3 * (q 1) - 2*e
  let c := (3 * (q 2) - e)/2
  let d := (3 * (q 3) - e)/2
  let lo := (q 4)
  let hi := (q 5)
  decide ((a < lo ∧ hi < b) ∨ (c < lo ∧ hi < d) ∨
    (a < lo ∧ hi < d ∧ c < b) ∨ (c < lo ∧ hi < b ∧ a < d))

def verdicts (s : List Int) : List Int :=
  [6, 7, 8, 9].map fun i => if accepts s i then 1 else 0

end Survey
