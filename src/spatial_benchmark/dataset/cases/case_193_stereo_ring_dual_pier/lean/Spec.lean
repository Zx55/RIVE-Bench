import SpatialProofs
import Std.Internal.Rat

namespace DualPier
open Std.Internal

structure Layout where
  upper : List Int
  eyes : List Int
  pane : Int
  faces : List Int
  jambs : List Int
  high : Int
  wall : Int
  ring : List Int

def run (w : Layout) (i : Nat) : Rat :=
  ((w.ring[1]! - w.upper[i]! : Int) : Rat) / (w.ring[0]! : Rat)

def fall (w : Layout) : Rat :=
  ((w.ring[2]! - w.high : Int) : Rat) / (w.ring[0]! : Rat)

def sight (w : Layout) (i : Nat) : Rat :=
  (w.upper[i]! : Rat) + (w.pane : Rat) * run w i

def recoveredDepth (w : Layout) : Rat :=
  ((w.upper[1]! - w.upper[0]! : Int) : Rat) / (run w 0 - run w 1)

abbrev reconstruction (w : Layout) : Prop :=
  w.upper[0]! < w.upper[1]! ∧ run w 0 ≠ run w 1 ∧
  recoveredDepth w = (w.ring[0]! : Rat) ∧
  (w.upper[0]! : Rat) + recoveredDepth w * run w 0 = (w.ring[1]! : Rat) ∧
  w.pane < w.ring[0]!

abbrev sameBearing (base other : Layout) (i : Nat) : Prop :=
  base.upper = other.upper ∧ base.faces = other.faces ∧ base.jambs = other.jambs ∧
  base.eyes = other.eyes ∧ base.pane = other.pane ∧ base.high = other.high ∧
  sight base i = sight other i ∧ fall base = fall other

def upperHeight (w : Layout) (x : Int) : Rat :=
  (w.high : Rat) + (x : Rat) * fall w

abbrev verticalScope (w : Layout) : Prop :=
  w.ring[2]! < w.wall ∧ (w.wall : Rat) < upperHeight w w.faces[0]! ∧
  (w.wall : Rat) < upperHeight w w.faces[1]!

def minRat (a b : Rat) : Rat := if a ≤ b then a else b

def crossFront (w : Layout) (i : Nat) (x : Int) : Rat :=
  (w.eyes[i]! : Rat) + (x : Rat) * ((w.ring[1]! - w.eyes[i]! : Int) : Rat) / (w.ring[0]! : Rat)

def margin (w : Layout) (i : Nat) : Int :=
  let lower := (w.jambs[0]! : Rat)
  let upper := (w.jambs[1]! : Rat)
  let a := crossFront w i w.faces[0]!
  let b := crossFront w i w.faces[1]!
  let m := minRat (minRat (a - lower) (upper - a)) (minRat (b - lower) (upper - b))
  m.num / Int.ofNat m.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end DualPier
