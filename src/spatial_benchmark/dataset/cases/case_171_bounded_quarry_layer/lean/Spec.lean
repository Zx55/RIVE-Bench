import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let sx := (q 1 - q 0)/4
  let sy := q 4*(q 3 - q 2)/4
  let h (j : Nat) := q (j+2) - sx*q j - sy*q (j+1) - q 5
  let z₀ := h i
  let z₁ := h (i+3)
  let t := z₀/(z₀-z₁)
  let x := q i + t*(q (i+3)-q i)
  let y := q (i+1) + t*(q (i+4)-q (i+1))
  decide (z₀*z₁ < 0 ∧ q 6 < x ∧ x < q 7 ∧ q 8 < y ∧ y < q 9)

def verdicts (s : List Int) : List Int :=
  [16, 22, 28, 10].map fun i => if accepts s i then 1 else 0

end Survey
