import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let dx := s[0]!
  let dz := s[1]!
  let air := s[2]!*dx
  let water := (-s[3]!)*9*dz
  [6,7,8,9].map fun i =>
    let x := s[i]!*dz + air
    let a := s[4]!*dz-x
    let b := s[5]!*dz-x
    if 4*dx = 3*dz ∧ (a ≤ 0 ∨ a*a*319 < water*water) ∧
       0 < b ∧ water*water < b*b*319 then 1 else 0

end Survey
