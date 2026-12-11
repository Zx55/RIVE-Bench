import SpatialProofs

namespace Spillway

open SpatialProofs (Interval)

structure Mouth (α : Type) where
  left : α
  right : α

structure World where
  gx : Int
  gy : Int
  startX : Int
  startY : Int
  curb : Int
  width : Int
  mouths : Fin 4 → Mouth Int

structure Evidence where
  gx : Interval
  gy : Interval
  startX : Interval
  startY : Interval
  curb : Interval
  width : Interval
  mouth : Fin 4 → Mouth Interval
  encounter : Interval

abbrev Between (i : Interval) (s x : Int) : Prop :=
  i.lo * s ≤ x ∧ x ≤ i.hi * s

structure Fits (e : Evidence) (scale : Int) (w : World) : Prop where
  gx : Between e.gx scale w.gx
  gy : Between e.gy scale w.gy
  startX : Between e.startX scale w.startX
  startY : Between e.startY scale w.startY
  curb : Between e.curb scale w.curb
  width : Between e.width scale w.width
  mouth : ∀ i : Fin 4, Between (e.mouth i).left scale (w.mouths i).left ∧
    Between (e.mouth i).right scale (w.mouths i).right

/-- At the blue curb the first coordinate has numerator `hitX` and denominator `gy`. -/
abbrev hitX (w : World) : Int :=
  w.startX * w.gy + (w.curb - w.startY) * w.gx

abbrev ReachableCurb (w : World) : Prop :=
  0 < w.gx ∧ 0 < w.gy ∧ 0 < w.startX ∧ 0 < w.startY ∧ w.startY < w.curb ∧
    hitX w < w.width * w.gy

abbrev OpensAt (w : World) (i : Fin 4) : Prop :=
  ReachableCurb w ∧ (w.mouths i).left * w.gy < hitX w ∧
    hitX w < (w.mouths i).right * w.gy

/-- Endpoints computed conservatively from the individual raw measurement bands. -/
abbrev Certified (e : Evidence) : Prop :=
  0 < e.gx.lo ∧ 0 < e.gy.lo ∧ 0 < e.startX.lo ∧ 0 < e.startY.lo ∧
    e.startY.hi < e.curb.lo ∧ e.encounter.hi < e.width.lo ∧
    e.startX.lo ≤ e.encounter.lo ∧ e.startX.hi ≤ e.encounter.hi ∧
    (e.encounter.lo - e.startX.lo) * e.gy.hi ≤
      (e.curb.lo - e.startY.hi) * e.gx.lo ∧
    (e.curb.hi - e.startY.lo) * e.gx.hi ≤
      (e.encounter.hi - e.startX.hi) * e.gy.lo

abbrev Inside (e : Evidence) (i : Fin 4) : Prop :=
  (e.mouth i).left.hi < e.encounter.lo ∧ e.encounter.hi < (e.mouth i).right.lo

abbrev OutsideLeft (e : Evidence) (i : Fin 4) : Prop :=
  e.encounter.hi < (e.mouth i).left.lo

abbrev OutsideRight (e : Evidence) (i : Fin 4) : Prop :=
  (e.mouth i).right.hi < e.encounter.lo

end Spillway
