import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let land := (q 3) + (q 1) * ((q 3) - (q 2)) / (q 0)
  decide (land - 1 < (q (i+0)) ∧ (q (i+0)) < land + 1)

def verdicts (s : List Int) : List Int :=
  [4, 5, 6, 7].map fun i => if accepts s i then 1 else 0

end Survey
