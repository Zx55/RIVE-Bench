import SpatialProofs
import Std.Internal.Rat

namespace PoolSightline
open Std.Internal

structure Layout where
  camera : Int
  q : Int
  slope : Int
  cast : Int
  hEye : Int
  eyes : List Int
  panels : List (List Int)
  apertures : List (List Int)

def h (w : Layout) : Rat :=
  (w.camera : Rat) * ((w.cast - w.q : Int) : Rat) /
    (((w.q + w.slope*w.camera : Int)) : Rat)

def x (w : Layout) : Rat := (w.cast : Rat) - (w.slope : Rat)*h w

abbrev consistent (w : Layout) : Prop :=
  (w.q : Rat) * ((w.camera : Rat) + h w) = x w * (w.camera : Rat) ∧
  x w + (w.slope : Rat)*h w = (w.cast : Rat) ∧ 0 < h w ∧ (w.q : Rat) < x w

abbrev belowScreens (w : Layout) : Prop :=
  h w * ((w.panels[0]![1]! - w.q : Int) : Rat) / (x w - (w.q : Rat)) < 1820 ∧
  h w * ((w.panels[1]![1]! - w.q : Int) : Rat) / (x w - (w.q : Rat)) < 1820

def lo (a b : Rat) : Rat := if a ≤ b then a else b
def hi (a b : Rat) : Rat := if a ≤ b then b else a

def edge (w : Layout) (eye pane : Nat) (face : Int) : Rat :=
  let g := (face : Rat) / x w
  let u := (1 - g) * (w.eyes[eye]! : Rat)
  let v := (w.hEye : Rat) + g * (h w - (w.hEye : Rat))
  let bounds := w.apertures[pane]!
  lo (lo (u - (bounds[0]! : Rat)) ((bounds[1]! : Rat) - u))
     (lo (v - (bounds[2]! : Rat)) ((bounds[3]! : Rat) - v))

def wholePane (w : Layout) (eye pane : Nat) : Rat :=
  let depth := w.panels[if pane = 0 then 0 else 1]!
  lo (edge w eye pane depth[0]!) (edge w eye pane depth[1]!)

def far (w : Layout) (eye : Nat) : Rat :=
  hi (wholePane w eye 1) (wholePane w eye 2)

def margin (w : Layout) (eye : Nat) : Int :=
  let m := lo (wholePane w eye 0) (far w eye)
  m.num / Int.ofNat m.den

def nearOnly (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i => decide (0 < wholePane w i 0)

def farOnly (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i => decide (0 < far w i)

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i => decide (0 < margin w i)

end PoolSightline
