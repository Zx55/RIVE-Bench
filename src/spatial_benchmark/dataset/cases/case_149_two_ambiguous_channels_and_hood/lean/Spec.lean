import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let first := [(q 0),(q 1)]
  let second := [(q 2),(q 3)]
  let hits := first.flatMap fun a => second.filterMap fun b =>
    let p := (a+6)/4
    let r := (b-10)/4
    let x := 16/(p-r)
    let y := -6 + p*x
    if r < p ∧ (q 4) < x ∧ x < (q 5) ∧ (q 6) < y ∧ y < (q 7)
    then
      let eye := q i
      some (eye + 6*(y-eye)/x, eye + 3*(y-eye)/x)
    else none
  !hits.isEmpty && hits.all (fun (wall, shutter) =>
    decide (q 8 < wall ∧ wall < q 9) &&
    (decide (q 14 < shutter ∧ shutter < q 15) ||
     decide (q 16 < shutter ∧ shutter < q 17)))

def verdicts (s : List Int) : List Int :=
  [10, 11, 12, 13].map fun i => if accepts s i then 1 else 0

end Survey
