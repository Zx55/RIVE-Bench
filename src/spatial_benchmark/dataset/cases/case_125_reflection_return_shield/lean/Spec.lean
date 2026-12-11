import SpatialProofs
import Std.Internal.Rat

namespace ReturnShield
open Std.Internal

structure Layout where
  rail : Int
  mirror : Int
  mirrorY : List Int
  tag : List Int
  sleeve : List Int
  shield : List Int
  walks : List (List Int)

def low (a b : Rat) : Rat := if a ≤ b then a else b
def high (a b : Rat) : Rat := if a ≤ b then b else a

def denominator (w : Layout) : Rat := (2*w.mirror - w.tag[0]! - w.rail : Int)

def inRay (w : Layout) (eye face : Int) : Rat :=
  (eye : Rat) + ((face - w.rail : Int) : Rat) * ((w.tag[1]! - eye : Int) : Rat) / denominator w

def outRay (w : Layout) (eye face : Int) : Rat :=
  (w.tag[1]! : Rat) + ((face - w.tag[0]! : Int) : Rat) * ((eye - w.tag[1]! : Int) : Rat) / denominator w

abbrev joinsAtMirror (w : Layout) (eye : Int) : Prop :=
  inRay w eye w.mirror = outRay w eye w.mirror

abbrev ordered (w : Layout) : Prop :=
  w.rail < w.sleeve[0]! ∧ w.sleeve[0]! < w.sleeve[1]! ∧ w.sleeve[1]! < w.tag[0]! ∧
  w.tag[0]! < w.shield[0]! ∧ w.shield[0]! < w.shield[1]! ∧ w.shield[1]! < w.mirror

-- Both the ray-at-depth and every swept bound are affine in each of the
-- depth and walk coordinates with the other held fixed.
def sweep (eyes faces : List Int) (ray : Int → Int → Rat) : Rat × Rat :=
  let values := eyes.flatMap fun eye => faces.map (ray eye)
  (values.foldl low 100000, values.foldl high (-100000))

def apertureClear (v : Rat × Rat) (band : List Int) : Rat :=
  low (v.1 - (band[0]! : Rat)) ((band[1]! : Rat) - v.2)

def blockerClear (v : Rat × Rat) (band : List Int) : Rat :=
  high ((band[2]! : Rat) - v.2) (v.1 - (band[3]! : Rat))

def blockerInside (v : Rat × Rat) (band : List Int) : Rat :=
  low (v.1 - (band[2]! : Rat)) ((band[3]! : Rat) - v.2)

def near2 (band : List Int) : List Int := [band[0]!, band[1]!]

def incomingClear (w : Layout) (eyes : List Int) : Rat :=
  let a := apertureClear (sweep eyes [w.mirror] (inRay w)) w.mirrorY
  let b := blockerClear (sweep eyes (near2 w.sleeve) (inRay w)) w.sleeve
  let c := blockerClear (sweep eyes (near2 w.shield) (inRay w)) w.shield
  low (low a b) c

def bothLegs (w : Layout) (eyes : List Int) : Rat :=
  low (incomingClear w eyes) (blockerClear (sweep eyes (near2 w.shield) (outRay w)) w.shield)

def endpointMargin (w : Layout) (walk : Nat) (last : Bool) : Rat :=
  bothLegs w [w.walks[walk]![if last then 1 else 0]!]

abbrev interiorReturnHit (w : Layout) (walk : Nat) (eye : Int) : Prop :=
  w.walks[walk]![0]! < eye ∧ eye < w.walks[walk]![1]! ∧
  0 < incomingClear w [eye] ∧
  0 < blockerInside (sweep [eye] (near2 w.shield) (outRay w)) w.shield

abbrev sleeveHit (w : Layout) (walk : Nat) (eye : Int) : Prop :=
  w.walks[walk]![0]! < eye ∧ eye < w.walks[walk]![1]! ∧
  0 < blockerInside (sweep [eye] (near2 w.sleeve) (inRay w)) w.sleeve

abbrev beyondMirror (w : Layout) (walk : Nat) (eye : Int) : Prop :=
  w.walks[walk]![0]! < eye ∧ eye < w.walks[walk]![1]! ∧
  (w.mirrorY[1]! : Rat) < inRay w eye w.mirror

def margin (w : Layout) (walk : Nat) : Int :=
  let r := bothLegs w w.walks[walk]!
  r.num / Int.ofNat r.den

def incomingOnly (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i => decide (0 < incomingClear w w.walks[i]!)

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter fun i => decide (0 < margin w i)

end ReturnShield
