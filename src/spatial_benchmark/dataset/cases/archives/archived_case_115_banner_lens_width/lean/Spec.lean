import SpatialProofs
import Std.Internal.Rat

namespace BannerWidth
open Std.Internal

def ratMin (a b : Rat) : Rat := if a ≤ b then a else b

structure Layout where
  eye : Int
  widths : List Int
  depths : List Int
  lateral : List Int

def distance (w : Layout) (i : Nat) : Rat := ((w.depths[i]! - w.eye) : Rat)

def width (w : Layout) (i : Nat) : Rat := (w.widths[i]! : Rat) / distance w i

def edge (w : Layout) (i : Nat) (sign : Rat) : Rat :=
  ((w.lateral[i]! : Rat) + sign * (w.widths[i]! : Rat) / 2) / distance w i

abbrev separated (w : Layout) : Prop :=
  edge w 0 1 < edge w 1 (-1) ∧ edge w 1 1 < edge w 2 (-1) ∧
  edge w 2 1 < edge w 3 (-1)

def margin (w : Layout) (i : Nat) : Int :=
  let ratios := ([0,1,2,3].filter (fun j => j != i)).map (fun j => width w i - width w j)
  let lo := 10000 * ratios.foldl ratMin (1000 : Rat)
  lo.num / Int.ofNat lo.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end BannerWidth
