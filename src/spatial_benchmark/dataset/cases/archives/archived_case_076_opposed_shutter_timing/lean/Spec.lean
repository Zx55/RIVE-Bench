import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let t := s[0]!
  let h := s[1]!
  [0,1,2,3].map fun i =>
    let a := s[2+i]!
    let b := s[6+i]!
    if max 0 (max (-h-a) (b-h)) < min t (min (h-a) (b+h)) then 1 else 0

end Survey
