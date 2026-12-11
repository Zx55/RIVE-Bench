import SpatialProofs
import Std.Internal.Rat

namespace StereoDoor
open Std.Internal

structure Layout where
  upper : List Int
  eyes : List Int
  glass : Int
  faces : List Int
  jambs : List Int
  high : Int
  low : Int
  ring : List Int

def sight (w : Layout) (i : Nat) : Rat :=
  (w.upper[i]! : Rat) + (w.glass : Rat) * ((w.ring[1]! - w.upper[i]! : Int) : Rat) /
    (w.ring[0]! : Rat)

def recoveredDepth (w : Layout) : Rat :=
  let eyeDiff : Rat := (w.upper[1]! - w.upper[0]! : Int)
  (w.glass : Rat) * eyeDiff / (eyeDiff + sight w 0 - sight w 1)

abbrev reconstruction (w : Layout) : Prop :=
  recoveredDepth w = (w.ring[0]! : Rat) ∧
  (w.upper[0]! : Rat) + recoveredDepth w * (sight w 0 - (w.upper[0]! : Rat)) /
    (w.glass : Rat) = (w.ring[1]! : Rat)

def height (w : Layout) (x : Int) : Rat :=
  (w.high : Rat) + (x : Rat) * ((w.low - w.high : Int) : Rat) / (w.ring[0]! : Rat)

abbrev abovePortal (w : Layout) : Prop :=
  (3030 : Rat) < height w w.faces[0]! ∧ (3030 : Rat) < height w w.faces[1]!

def minRat (a b : Rat) : Rat := if a ≤ b then a else b

def cross (w : Layout) (i : Nat) (x : Int) : Rat :=
  (w.eyes[i]! : Rat) + (x : Rat) * ((w.ring[1]! - w.eyes[i]! : Int) : Rat) / (w.ring[0]! : Rat)

def margin (w : Layout) (i : Nat) : Int :=
  let lower := (w.jambs[0]! : Rat)
  let upper := (w.jambs[1]! : Rat)
  let a := cross w i w.faces[0]!
  let b := cross w i w.faces[1]!
  let m := minRat (minRat (a - lower) (upper - a)) (minRat (b - lower) (upper - b))
  m.num / Int.ofNat m.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end StereoDoor
