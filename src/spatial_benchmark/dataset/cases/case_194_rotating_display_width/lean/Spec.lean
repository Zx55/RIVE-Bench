import SpatialProofs
import Std.Internal.Rat

namespace RotatingDisplay
open Std.Internal

structure Layout where
  sides : List Int
  stop : List Int
  guides : List (List Int)

def square (x : Rat) : Rat := x*x

def measure (w : Layout) (x y : Int) : Rat :=
  square ((x*w.sides[0]! + y*w.sides[1]! : Int) : Rat) / ((x*x+y*y : Int) : Rat)

def supportsInterior (w : Layout) : Bool :=
  decide (w.stop[0]! * w.sides[1]! ≤ w.stop[1]! * w.sides[0]!)

-- The interior support direction is parallel to the vector of side lengths.
def fullSupport (w : Layout) : Rat :=
  if supportsInterior w then
    (w.sides[0]! * w.sides[0]! + w.sides[1]! * w.sides[1]! : Int)
  else measure w w.stop[0]! w.stop[1]!

def availableSpan (w : Layout) (i : Nat) : Rat :=
  let g := w.guides[i]!
  (2 * min (-g[0]!) g[1]! : Int)

def endpointsOnly (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i =>
    decide ((w.sides[0]! : Rat) < availableSpan w i ∧
      measure w w.stop[0]! w.stop[1]! < square (availableSpan w i))

def margin (w : Layout) (i : Nat) : Int :=
  let slack := (square (availableSpan w i) - fullSupport w) / 1000
  slack.num / Int.ofNat slack.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end RotatingDisplay
