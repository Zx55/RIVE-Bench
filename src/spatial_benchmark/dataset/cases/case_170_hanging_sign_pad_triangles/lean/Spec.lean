import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let m := (q 3 - q 1) / (q 2 - q 0)
  let n := (q 7 - q 5) / (q 6 - q 4)
  let a := q 1 - m*q 0
  let b := q 5 - n*q 4
  let u := (b - a)/(m - n)
  let v := m*u+a
  let dir : Rat := if s[8]! > 0 then 1 else -1
  let x := dir*v
  let y := -dir*u
  let side (j k : Nat) := (q k-q j)*(y-q (j+1))-(q (k+1)-q (j+1))*(x-q j)
  let e := side i (i+2)
  let f := side (i+2) (i+4)
  let g := side (i+4) i
  decide (
    m ≠ n ∧
    ((0 < e ∧ 0 < f ∧ 0 < g) ∨ (e < 0 ∧ f < 0 ∧ g < 0)))

def verdicts (s : List Int) : List Int :=
  [21, 15, 9, 27].map fun i => if accepts s i then 1 else 0

end Survey
