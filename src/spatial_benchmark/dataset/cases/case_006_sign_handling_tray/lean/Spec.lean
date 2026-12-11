import SpatialProofs

namespace SignTray

open SpatialProofs (Interval)

structure Point where
  x : Int
  y : Int
  deriving DecidableEq

inductive Rail
  | r1 | r2 | r3 | r4 | r5 | r6
  deriving DecidableEq

structure Track (α : Type) where
  r1 : α
  r2 : α
  r3 : α
  r4 : α
  r5 : α
  r6 : α

abbrev Track.at (t : Track α) : Rail → α
  | .r1 => t.r1
  | .r2 => t.r2
  | .r3 => t.r3
  | .r4 => t.r4
  | .r5 => t.r5
  | .r6 => t.r6

inductive Choice
  | a | b | c | d
  deriving DecidableEq

def Choice.pair : Choice → Rail × Rail
  | .a => (.r3, .r5)
  | .b => (.r1, .r3)
  | .c => (.r4, .r6)
  | .d => (.r2, .r4)

/-- Coordinates use 1/83 mm. Each rail coordinate is read at the
projected Y of the weight line. Exact worlds have parallel rails. -/
structure World where
  center : Point
  originX : Int
  halfTurn : Bool
  drift : Int
  clipX : Int
  diamondX : Int
  rails : Track Int

abbrev lineOne (p : Point) : Int := p.x + p.y
abbrev lineTwo (p : Point) : Int := 5 * p.y - 2 * p.x

abbrev trayX (w : World) : Int :=
  w.originX + (if w.halfTurn then -w.center.x else w.center.x) + w.drift

abbrev TurnMarks (w : World) : Prop :=
  if w.halfTurn then w.clipX < w.diamondX else w.diamondX < w.clipX

abbrev Between (w : World) (option : Choice) : Prop :=
  let (lo, hi) := option.pair
  w.rails.at lo < trayX w ∧ trayX w < w.rails.at hi

structure Evidence where
  first : Interval
  second : Interval
  center : Interval
  origin : Interval
  drift : Interval
  clip : Interval
  diamond : Interval
  rails : Track Interval

structure Admissible (e : Evidence) (w : World) : Prop where
  crossed : TurnMarks w
  first : e.first.Contains (lineOne w.center)
  second : e.second.Contains (lineTwo w.center)
  origin : e.origin.Contains w.originX
  drift : e.drift.Contains w.drift
  clip : e.clip.Contains w.clipX
  diamond : e.diamond.Contains w.diamondX
  rails : ∀ r, (e.rails.at r).Contains (w.rails.at r)

/-- The constants one and five eliminate the Y coordinate. -/
abbrev CenterBand (e : Evidence) : Prop :=
  7 * e.center.lo ≤ 5 * e.first.lo - e.second.hi ∧
  5 * e.first.hi - e.second.lo ≤ 7 * e.center.hi

abbrev PoseBand (e : Evidence) : Prop :=
  e.clip.hi < e.diamond.lo

def projection (e : Evidence) : Interval :=
  ⟨e.origin.lo - e.center.hi + e.drift.lo, e.origin.hi - e.center.lo + e.drift.hi⟩

abbrev Inside (e : Evidence) (p : Choice) : Prop :=
  (e.rails.at p.pair.1).hi < (projection e).lo ∧
  (projection e).hi < (e.rails.at p.pair.2).lo

abbrev Outside (e : Evidence) (p : Choice) : Prop :=
  (projection e).hi < (e.rails.at p.pair.1).lo ∨
  (e.rails.at p.pair.2).hi < (projection e).lo

end SignTray
