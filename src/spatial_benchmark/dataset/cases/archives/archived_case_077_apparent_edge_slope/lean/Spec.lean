import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  [2,5,8,11].map fun i =>
    if 5*s[i+1]!.natAbs > (s[1]!*s[i]! - s[0]!*s[i+2]!).natAbs then 1 else 0

end Survey
