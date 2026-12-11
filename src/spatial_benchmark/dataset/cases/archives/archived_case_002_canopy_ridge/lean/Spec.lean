import SpatialProofs

namespace Canopy

open SpatialProofs (Interval)

inductive Pad where
  | a | b | c | d
  deriving DecidableEq

structure Footprint where
  left : Int
  right : Int
  front : Int
  back : Int

structure World where
  leftAtZero : Int
  rightAtZero : Int
  leftRise : Int
  rightRise : Int
  ridgeX : Int
  roofFront : Int
  roofBack : Int
  pad : Pad → Footprint

abbrev leftZ (w : World) (x : Int) : Int := w.leftAtZero + w.leftRise * x
abbrev rightZ (w : World) (x : Int) : Int := w.rightAtZero - w.rightRise * x
abbrev Ridge (w : World) : Prop := leftZ w w.ridgeX = rightZ w w.ridgeX

abbrev option (w : World) (p : Pad) : Prop :=
  (w.pad p).left ≤ w.ridgeX ∧ w.ridgeX ≤ (w.pad p).right ∧
  w.roofFront ≤ (w.pad p).back ∧ (w.pad p).front ≤ w.roofBack

structure FootprintBounds where
  left : Interval
  right : Interval
  front : Interval
  back : Interval

structure Evidence where
  lo : Int
  hi : Int
  leftRise : Interval
  rightRise : Interval
  leftLo : Interval
  rightLo : Interval
  leftHi : Interval
  rightHi : Interval
  pad : Pad → FootprintBounds

abbrev ContainsHeight (i : Interval) (height : Int) : Prop :=
  i.lo * 693000 ≤ height ∧ height ≤ i.hi * 693000

abbrev BoundsPad (b : FootprintBounds) (p : Footprint) : Prop :=
  b.left.Contains p.left ∧ b.right.Contains p.right ∧ b.front.Contains p.front ∧ b.back.Contains p.back

instance (b : FootprintBounds) (p : Footprint) : Decidable (BoundsPad b p) := by
  unfold BoundsPad Interval.Contains
  infer_instance

structure Admissible (b : Evidence) (w : World) : Prop where
  ridge : Ridge w
  bound_mL : b.leftRise.Contains w.leftRise
  bound_mR : b.rightRise.Contains w.rightRise
  bound_lLo : ContainsHeight b.leftLo (leftZ w b.lo)
  bound_rLo : ContainsHeight b.rightLo (rightZ w b.lo)
  bound_lHi : ContainsHeight b.leftHi (leftZ w b.hi)
  bound_rHi : ContainsHeight b.rightHi (rightZ w b.hi)
  in_depth : w.roofFront ≤ 1400 ∧ 1400 ≤ w.roofBack
  pad : ∀ p, BoundsPad (b.pad p) (w.pad p)

abbrev Brackets (b : Evidence) : Prop :=
  0 < b.leftRise.lo ∧ 0 < b.rightRise.lo ∧ b.leftLo.hi < b.rightLo.lo ∧ b.rightHi.hi < b.leftHi.lo

abbrev PadInside (b : Evidence) (p : Pad) : Prop :=
  (b.pad p).left.hi ≤ b.lo ∧ b.hi ≤ (b.pad p).right.lo ∧
  (b.pad p).front.hi ≤ 1400 ∧ 1400 ≤ (b.pad p).back.lo

end Canopy
