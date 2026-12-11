import SpatialProofs

namespace Partition

open SpatialProofs (Interval)

inductive Triple where
  | first | last
  deriving DecidableEq

inductive Pick where
  | a | b | c | d
  deriving DecidableEq

structure Gaps (α : Type) where
  one : α
  two : α
  three : α

def Gaps.pair (g : Gaps α) (i : Triple) : α × α :=
  match i with
  | .first => (g.one, g.two)
  | .last => (g.two, g.three)

abbrev Reversed (front rear : Gaps Int) (i j : Triple) : Prop :=
  (front.pair i).1 = (rear.pair j).2 ∧ (front.pair i).2 = (rear.pair j).1

structure Plates (α : Type) where
  red : α
  blue : α
  yellow : α
  green : α
  deriving DecidableEq

def Plates.get (p : Plates α) (option : Pick) : α :=
  match option with
  | .a => p.red
  | .b => p.blue
  | .c => p.yellow
  | .d => p.green

structure Query where
  marker : Int
  plates : Plates Int

structure Point where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq

/-- The normal to both partition faces follows y. Its x and z are unchanged. -/
def through (marker : Point) (rearFace : Int) : Point :=
  ⟨marker.x, rearFace, marker.z⟩

def distance (x p : Int) : Int :=
  max (x - p) (p - x)

abbrev Better (w : Query) (p q : Pick) : Prop :=
  p = q ∨ distance w.marker (w.plates.get p) < distance w.marker (w.plates.get q)

abbrev Nearest (w : Query) (p : Pick) : Prop :=
  Better w p .a ∧ Better w p .b ∧ Better w p .c ∧ Better w p .d

/-- Positive common denominators let the source theorem range over arbitrary rational readings. -/
abbrev Between (i : Interval) (s x : Int) : Prop :=
  i.lo * s ≤ x ∧ x ≤ i.hi * s

abbrev GapReads (b : Gaps Interval) (s : Int) (x : Gaps Int) : Prop :=
  Between b.one s x.one ∧ Between b.two s x.two ∧ Between b.three s x.three

abbrev Disjoint (i j : Interval) : Prop := i.hi < j.lo ∨ j.hi < i.lo

structure Evidence where
  front : Gaps Interval
  rear : Gaps Interval
  frontAnchor : Triple
  rearAnchor : Triple
  marker : Interval
  plates : Plates Interval

abbrev Excluded (e : Evidence) (i j : Triple) : Prop :=
  Disjoint (e.front.pair i).1 (e.rear.pair j).2 ∨
  Disjoint (e.front.pair i).2 (e.rear.pair j).1

structure World where
  gapScale : Int
  front : Gaps Int
  rear : Gaps Int
  frontAnchor : Triple
  rearAnchor : Triple
  xScale : Int
  query : Query

structure Admissible (e : Evidence) (w : World) : Prop where
  gapScale : 0 < w.gapScale
  frontRead : GapReads e.front w.gapScale w.front
  rearRead : GapReads e.rear w.gapScale w.rear
  overlap : Reversed w.front w.rear w.frontAnchor w.rearAnchor
  xScale : 0 < w.xScale
  localReads : w.frontAnchor = e.frontAnchor ∧ w.rearAnchor = e.rearAnchor →
    Between e.marker w.xScale w.query.marker ∧
    Between e.plates.red w.xScale w.query.plates.red ∧
    Between e.plates.blue w.xScale w.query.plates.blue ∧
    Between e.plates.yellow w.xScale w.query.plates.yellow ∧
    Between e.plates.green w.xScale w.query.plates.green

abbrev Upper (x p : Interval) : Int := max (x.hi - p.lo) (p.hi - x.lo)

abbrev Dominates (x p q : Interval) : Prop :=
  Upper x p < q.lo - x.hi ∨ Upper x p < x.lo - q.hi

end Partition
