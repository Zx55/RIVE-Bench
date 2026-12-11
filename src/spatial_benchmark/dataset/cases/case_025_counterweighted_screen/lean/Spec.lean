import SpatialProofs

namespace Workshop

open SpatialProofs (Interval)

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure World where
  twoRuns : Bool
  slideStart : Int
  slideStop : Int
  plateStart : Int
  plateStop : Int
  bodyLow : Int
  bodyHigh : Int
  bodyLeft : Int
  bodyRight : Int
  lugLeft : Int
  radius : Int
  keeperX : Mark → Int
  keeperZ : Mark → Int

abbrev travel (w : World) : Int := w.slideStop - w.slideStart
abbrev rise (w : World) : Int := w.plateStop - w.plateStart

-- Fixed tangent lengths and constant wraps cancel between the two stops.
abbrev Conserved (w : World) : Prop :=
  travel w + (if w.twoRuns then travel w else 0) - rise w = 0

abbrev ExactValid (w : World) : Prop :=
  400 ≤ w.slideStart ∧ w.slideStart < w.slideStop ∧ w.slideStop ≤ 1200 ∧
  w.slideStart % 100 = 0 ∧ w.slideStop % 100 = 0 ∧
  -415 ≤ w.plateStart ∧ w.plateStart < w.plateStop ∧ w.plateStop ≤ 880 ∧ Conserved w

abbrev LugClear (w : World) (pick : Mark) : Prop :=
  w.keeperX pick + w.radius < w.lugLeft

-- A perpendicular pin in the bank plane meets the face in the plate plane.
abbrev Obstructed (w : World) (pick : Mark) : Prop :=
  w.bodyLeft ≤ w.keeperX pick - w.radius ∧ w.keeperX pick + w.radius ≤ w.bodyRight ∧
  w.bodyLow + rise w ≤ w.keeperZ pick - w.radius ∧
  w.keeperZ pick + w.radius ≤ w.bodyHigh + rise w

abbrev Clear (w : World) (pick : Mark) : Prop :=
  0 ≤ w.radius ∧ (w.bodyHigh + rise w < w.keeperZ pick - w.radius ∨
  w.keeperZ pick + w.radius < w.bodyLow + rise w)

structure Evidence where
  travel : Interval
  low : Interval
  high : Interval
  left : Interval
  right : Interval
  lugLeft : Interval
  radius : Interval
  keeperX : Mark → Interval
  keeperZ : Mark → Interval

structure Admissible (e : Evidence) (w : World) : Prop where
  two : w.twoRuns = true
  conserved : Conserved w
  travel : e.travel.Contains (travel w)
  low : e.low.Contains w.bodyLow
  high : e.high.Contains w.bodyHigh
  left : e.left.Contains w.bodyLeft
  right : e.right.Contains w.bodyRight
  lugLeft : e.lugLeft.Contains w.lugLeft
  radius : e.radius.Contains w.radius
  keeperX : ∀ p, (e.keeperX p).Contains (w.keeperX p)
  keeperZ : ∀ p, (e.keeperZ p).Contains (w.keeperZ p)

abbrev Good (e : Evidence) (p : Mark) : Prop :=
  e.left.hi ≤ (e.keeperX p).lo - e.radius.hi ∧
  (e.keeperX p).hi + e.radius.hi ≤ e.right.lo ∧
  e.low.hi + 2 * e.travel.hi ≤ (e.keeperZ p).lo - e.radius.hi ∧
  (e.keeperZ p).hi + e.radius.hi ≤ e.high.lo + 2 * e.travel.lo

abbrev Outside (e : Evidence) (p : Mark) : Prop :=
  0 ≤ e.radius.lo ∧ (e.high.hi + 2 * e.travel.hi < (e.keeperZ p).lo - e.radius.hi ∨
  (e.keeperZ p).hi + e.radius.hi < e.low.lo + 2 * e.travel.lo)

abbrev LugOutside (e : Evidence) (p : Mark) : Prop :=
  (e.keeperX p).hi + e.radius.hi < e.lugLeft.lo

end Workshop
