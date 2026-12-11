import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def rmin (a b : Rat) : Rat := if a < b then a else b
def rmax (a b : Rat) : Rat := if a < b then b else a

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def phase (lo hi a b : Rat) : Rat × Rat :=
  let p := (lo-a)/(b-a)
  let q := (hi-a)/(b-a)
  (rmin p q, rmax p q)

def seesMost (s : List Int) (i : Nat) : Bool :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let yl := rmax ((3*q 0 - 4)/2) (3*q 4 - 8)
  let yh := rmin ((3*q 1 - 4)/2) (3*q 5 - 8)
  let zl := rmax ((3*q 2 - 12)/2) (3*q 6 - 24)
  let zh := rmin ((3*q 3 - 12)/2) (3*q 7 - 24)
  let (t0,t1) := phase yl yh (q i) (q (i+1))
  let (u0,u1) := phase zl zh (q (i+2)) (q (i+3))
  decide (rmin 1 (rmin t1 u1) - rmax 0 (rmax t0 u0) > 1/2)

def verdicts (s : List Int) : List Int :=
  [8,12,16,20].map fun i => if seesMost s i then 1 else 0

end Survey
