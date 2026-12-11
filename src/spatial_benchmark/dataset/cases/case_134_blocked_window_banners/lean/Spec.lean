import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def rmax (a b : Rat) : Rat := if a < b then b else a
def rmin (a b : Rat) : Rat := if a < b then a else b

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let ratio := mkRat s[1]! (2*s[0]!).natAbs
  let open0 := ratio * mkRat s[3]! 1
  let open1 := ratio * mkRat s[4]! 1
  let block0 := ratio * mkRat s[5]! 1
  let block1 := ratio * mkRat s[6]! 1
  [7,11,15,19].map fun i =>
    let p := mkRat (s[1]!*s[i+1]!) s[i]!.natAbs
    let q := mkRat (s[1]!*s[i+3]!) s[i+2]!.natAbs
    let a := rmin p q
    let b := rmax p q
    let w0 := rmax 0 (rmin b block0 - rmax a open0)
    let w1 := rmax 0 (rmin b open1 - rmax a block1)
    if mkRat s[2]! 1 < w0+w1 then 1 else 0

end Survey
