import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let v := 2*s[1]! - s[0]!
  let d := v-s[2]!
  let h := v-s[1]!
  let q := s[1]!-s[0]!
  let out := h*(s[3]!-s[0]!)
  let back := v-s[3]!
  let clears (k den a b : Int) := decide (k*b < s[6]!*den ∨ s[7]!*den < k*a)
  [8,10,12,14].map fun i =>
    if s[4]!*d ≤ h*s[i]! ∧ h*s[i+1]! ≤ s[5]!*d ∧
       clears out (d*q) s[i]! s[i+1]! = true ∧
       clears back d s[i]! s[i+1]! = true then 1 else 0

end Survey
