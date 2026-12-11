import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let a := (q (i+0))
  let b := (q (i+1))
  let e := (q (i+2)) + (q 5)
  let f := (q (i+3)) + (q 5)
  let sight (target depth pos : Rat) := (target-pos)/depth
  let openRay (target depth pos : Rat) :=
    let y := pos + (q 2)*sight target depth pos
    (q 3) < y ∧ y < (q 4)
  decide ((sight a (q 0) e - sight b (q 1) e) * (sight a (q 0) f - sight b (q 1) f) < 0
    ∧ openRay a (q 0) e ∧ openRay a (q 0) f ∧ openRay b (q 1) e ∧ openRay b (q 1) f)

def verdicts (s : List Int) : List Int :=
  [6, 10, 14, 18].map fun i => if accepts s i then 1 else 0

end Survey
