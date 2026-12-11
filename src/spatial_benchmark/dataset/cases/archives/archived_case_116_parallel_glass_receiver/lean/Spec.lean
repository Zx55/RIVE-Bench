import SpatialProofs
import Std.Internal.Rat

namespace CellBeam
open Std.Internal

def ratMin (a b : Rat) : Rat := if a ≤ b then a else b

structure Layout where
  air : List Int
  inside : List Int
  cell : List Int
  emitters : List Int
  guard : List Int
  guardDepth : List Int
  strip : List Int
  stripDepth : Int

def slope (pair : List Int) : Rat := (pair[0]! : Rat) / (pair[1]! : Rat)

def sinSquared (m : Rat) : Rat := m*m / (1+m*m)

def refractionIndexSquared (w : Layout) : Rat :=
  sinSquared (slope w.air) / sinSquared (slope w.inside)

def position (w : Layout) (i : Nat) (distance : Int) : Rat :=
  let d := (w.cell[1]! - w.cell[0]! : Int)
  (w.emitters[i]! : Rat) + ((distance - d : Int) : Rat) * slope w.air + (d : Rat) * slope w.inside

def atBand (value : Rat) (limits : List Int) : Rat :=
  ratMin (value - (limits[0]! : Rat)) ((limits[1]! : Rat) - value)

def continuousGuard (w : Layout) (i : Nat) : Rat :=
  ratMin (atBand (position w i w.guardDepth[0]!) w.guard)
    (atBand (position w i w.guardDepth[1]!) w.guard)

def margin (w : Layout) (i : Nat) : Int :=
  let edge := ratMin (continuousGuard w i) (atBand (position w i w.stripDepth) w.strip)
  edge.num / Int.ofNat edge.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end CellBeam
