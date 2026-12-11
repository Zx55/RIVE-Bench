import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let dx := s[14]! - s[13]!
  let dd := s[0]! * dx
  let project (x : Int) :=
    x * dd + s[1]! * (s[4]! * dx + (x - s[13]!) * (s[15]! - s[4]!))
  [5,7,9,11].map fun i =>
    if [s[i]!, s[i+1]!].all fun x => decide (s[2]!*dd < project x ∧ project x < s[3]!*dd)
    then 1 else 0

end Survey
