import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let t := s[3]! - s[2]!
  let den := 12*s[0]!
  let y := 12*s[1]!*(s[4]!-t) + 5*s[0]!*t
  [5,7,9,11].map fun i =>
    if 3*s[0]! = 4*s[1]! ∧ den*s[i]! < y ∧ y < den*s[i+1]! then 1 else 0

end Survey
