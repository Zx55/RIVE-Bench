import SpatialProofs
import Std.Internal.Rat

namespace DockReflection
open Std.Internal

structure Layout where
  eye : Int
  water : Int
  stem : Int
  rails : List Int

def height (w : Layout) : Rat :=
  (w.eye : Rat) * ((w.stem : Rat) / (w.water : Rat) - 1)

abbrev reflectionFits (w : Layout) : Prop :=
  370 < w.water ∧ w.water < 6890 ∧ 0 < height w ∧
  (w.water : Rat) * ((w.eye : Rat) + height w) = (w.stem * w.eye : Int)

def cost (w : Layout) (i : Nat) : Rat :=
  let d := (w.rails[i]! : Rat) - height w
  if d < 0 then -d else d

def ratMin (a b : Rat) : Rat := if a ≤ b then a else b

def margin (w : Layout) (i : Nat) : Int :=
  let intervals := ([0,1,2,3].filter (fun j => j != i)).map (fun j => cost w j - cost w i)
  let x := intervals.foldl ratMin 1000000
  x.num / Int.ofNat x.den

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end DockReflection
