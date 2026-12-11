import SpatialProofs
import Std.Internal.Rat

namespace FoldedProjector
open Std.Internal

structure Layout where
  lamp : Int
  card : Int
  gobo : List Int
  post : List Int
  half : Int
  tapes : List (List (List Int))

def rmin (a b : Rat) : Rat := if a ≤ b then a else b
def rmax (a b : Rat) : Rat := if a ≤ b then b else a

def segmentClearance (w : Layout) (a b : List Int) : Rat :=
  let cast : List (Rat × Rat) := [a,b].flatMap fun p =>
    [-w.half,w.half].map fun d =>
      ((p[0]! - w.lamp : Int), (p[1]! + d : Int))
  let wedge := cast.map (fun (x,y) =>
    x * (w.gobo[1]! : Rat) / ((w.gobo[0]! - w.lamp : Int) : Rat) - rmax y (-y))
  let acrossPost := cast.flatMap fun (x,y) => [0,1].map fun k =>
    ((w.post[k]! - w.lamp : Int) : Rat) * y / x
  let hi := acrossPost.foldl rmax (-100000)
  let lo := acrossPost.foldl rmin 100000
  let shadow := rmax ((w.post[2]! : Rat)-hi) (lo-(w.post[3]! : Rat))
  rmin shadow (wedge.foldl rmin 100000)

def tapeClearance (w : Layout) (k : Nat) : Rat :=
  let points := w.tapes[k]!
  let sections := points.zip points.tail
  (sections.map fun (a,b) => segmentClearance w a b).foldl rmin 100000

def margin (w : Layout) (k : Nat) : Int :=
  let m := tapeClearance w k
  m.num / Int.ofNat m.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i => decide (0 < margin w i)

def endpointsOnly (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i =>
    w.tapes[i]!.all fun p => decide (0 < segmentClearance w p p)

end FoldedProjector
