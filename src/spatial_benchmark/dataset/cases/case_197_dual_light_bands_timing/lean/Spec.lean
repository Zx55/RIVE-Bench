import SpatialProofs
import Std.Internal.Rat

namespace Survey
open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def rmin (a b : Rat) : Rat := if a ≤ b then a else b
def rmax (a b : Rat) : Rat := if a ≤ b then b else a

def projectedWindows (s : List Int) (i : Nat) (point : Bool := false) : Rat × Rat :=
  let q (j : Nat) : Rat := (s[j]! : Rat)
  let gain := q 1 / q 0
  let left := 9 + 2 * i
  let right := left + 1
  let centroid := (q left+q right) / 2
  let lo := if point then centroid else q left
  let hi := if point then centroid else q right
  let u := gain * (q 4 - (q 2+q 3)/2) / 2
  let v := gain * ((q 5+q 6)/2 - q 7) / 2
  let earliest := rmax 0 (rmax ((hi-gain*q 3)/u) ((gain*q 5-lo)/v))
  let latest := rmin (q 8/4) (rmin ((lo-gain*q 2)/u) ((gain*q 6-hi)/v))
  (earliest,latest)

def margin (s : List Int) (i : Nat) : Int :=
  let window := projectedWindows s i
  let n := 1000 * (window.2 - window.1)
  n.num / Int.ofNat n.den

def verdicts (s : List Int) : List Int :=
  [0,1,2,3].map fun i => if 0 < margin s i then 1 else 0

def litCenters (s : List Int) : List Int :=
  [0,1,2,3].map fun i =>
    let w := projectedWindows s i true
    if w.1 < w.2 then 1 else 0

end Survey
