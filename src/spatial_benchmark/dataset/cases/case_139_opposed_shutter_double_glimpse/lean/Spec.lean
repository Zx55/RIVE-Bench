import SpatialProofs
import Std.Internal.Rat

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

open Std.Internal

def lower (a b : Rat) : Rat := if a < b then a else b
def upper (a b : Rat) : Rat := if a < b then b else a

def openWindow (s : List Int) (k : Int) (i j : Nat) : Bool :=
  let nearA := mkRat (767 * k) 2400
  let nearB := mkRat (833 * k) 2400
  let farA := mkRat (1567 * k) 2400
  let farB := mkRat (1633 * k) 2400
  let lo := upper 0 (upper (upper nearA nearB - (s[i+1]! : Rat))
    ((s[j]! : Rat) - lower farA farB))
  let hi := lower (s[8]! : Rat) (lower (lower nearA nearB - (s[i]! : Rat))
    ((s[j+1]! : Rat) - upper farA farB))
  decide (lo < hi)

def verdicts (s : List Int) : List Int :=
  [9,10,11,12].map fun i =>
    let windows := [(0,4),(0,6),(2,4),(2,6)].filter fun (a,b) => openWindow s s[i]! a b
    if windows.length = 2 then 1 else 0

end Survey
