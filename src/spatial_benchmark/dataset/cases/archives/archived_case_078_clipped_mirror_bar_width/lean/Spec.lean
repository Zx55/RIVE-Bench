import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def rmax (a b : Rat) : Rat := if a < b then b else a
def rmin (a b : Rat) : Rat := if a < b then a else b

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let e := s[0]!
  let gauge := mkRat s[4]! 2
  [5,8,11,14].map fun i =>
    let y := s[i+2]!
    let edge (k : Int) := mkRat (y+e) 1 - mkRat (e*y) k.natAbs
    let a := rmax (mkRat s[i]! 1) (edge s[1]!)
    let b := rmin (mkRat s[i+1]! 1) (edge s[2]!)
    if gauge < mkRat s[3]! y.natAbs * (b-a) then 1 else 0

end Survey
