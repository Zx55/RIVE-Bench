import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

/- The screen thickness comes from the 0.10-unit strips at 13.8
   rendered units per 22 scene ticks. Evaluate both opening faces. -/
def verdictsFor (mode : Nat) (s : List Int) : List Int :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let half : Rat := 11 / 138
  let x := (q 2 * q 0 - q 1 * q 3) / (q 2 - q 1)
  let proj (j : Nat) (d : Rat) := x + 12 * (q j - x) / d
  let faces (d : Nat) := [q d - half, q d + half]
  let covered (lo hi : Rat) (start depth : Nat) :=
    let throughSlot (k : Nat) :=
      (faces depth).all fun d => decide (proj k d < lo ∧ hi < proj (k + 1) d)
    throughSlot start || throughSlot (start + 2)
  [14, 16, 18, 20].map fun i =>
    let l := q i
    let r := q (i + 1)
    let near := covered l r 6 4
    let far := covered l r 10 5
    let ends (start depth : Nat) := covered l l start depth && covered r r start depth
    let envelope (start depth : Nat) :=
      (faces depth).all fun d => decide (proj start d < l ∧ r < proj (start + 3) d)
    let yes := match mode with
      | 1 => near
      | 2 => far
      | 3 => ends 6 4 && ends 10 5
      | 4 => envelope 6 4 && envelope 10 5
      | _ => near && far
    if yes then 1 else 0

def verdicts (s : List Int) : List Int := verdictsFor 0 s

end Survey
