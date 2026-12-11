import SpatialProofs
import Std.Internal.Rat

namespace ParallaxStripe
open Std.Internal

def ratMin (a b : Rat) : Rat := if a ≤ b then a else b

structure Layout where
  station : Int
  readings : List Int
  depths : List Int
  stripe : List Int
  faces : List Int

def intercept (w : Layout) (i : Nat) (x : Int) : Rat :=
  (w.station : Rat) + (x : Rat) *
    ((w.readings[i]! : Rat) / 4000 - (w.station : Rat) / (w.depths[i]! : Rat))

-- Linearity through a finite pane makes the two intercepts bound the ray segment.
def continuousOverlap (w : Layout) (i : Nat) : Rat :=
  let a := intercept w i w.faces[0]!
  let b := intercept w i w.faces[1]!
  let lo := (w.stripe[0]! : Rat)
  let hi := (w.stripe[1]! : Rat)
  let upper := if a ≤ b then b else a
  let lower := ratMin a b
  ratMin (upper - lo) (hi - lower)

def margin (w : Layout) (i : Nat) : Int :=
  let sl := continuousOverlap w i
  sl.num / Int.ofNat sl.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end ParallaxStripe
