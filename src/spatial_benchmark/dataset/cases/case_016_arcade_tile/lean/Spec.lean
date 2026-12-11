import SpatialProofs

namespace TileArcade
open SpatialProofs (Interval)

abbrev FlatPoint := Int × Int

inductive Turn where
  | zero | north | west | south
  deriving DecidableEq, Repr

abbrev turns : List Turn := [.zero, .north, .west, .south]

def rotate (q : Turn) (p : FlatPoint) : FlatPoint :=
  match q with
  | .zero => p
  | .north => (-p.2, p.1)
  | .west => (-p.1, -p.2)
  | .south => (p.2, -p.1)

def inverseTurn (q : Turn) : Turn :=
  match q with
  | .north => .south
  | .south => .north
  | other => other

def axisChanges (q : Turn) : Bool := q == .north || q == .south

inductive Pick where
  | a | b | c | d
  deriving DecidableEq, Repr

abbrev allPicks : List Pick := [.a, .b, .c, .d]

structure World where
  tileAlongNorthSouth : Bool
  bores : List FlatPoint
  pocketsAlongNorthSouth : Bool
  post : FlatPoint
  postToBoreGap : Int
  installed : Turn
  markers : Pick → FlatPoint
  radius : Int

def exactTurns (w : World) : List Turn := turns.filter fun q =>
  let axisFit := (if axisChanges q then !w.tileAlongNorthSouth else w.tileAlongNorthSouth) == w.pocketsAlongNorthSouth
  let postFit := w.bores.any fun p =>
    let rp := rotate q p
    decide ((rp.1 - w.post.1)^2 + (rp.2 - w.post.2)^2 ≤ w.postToBoreGap^2)
  axisFit && postFit

abbrev along (w : World) (p : Pick) : FlatPoint := rotate (inverseTurn w.installed) (w.markers p)

-- For a disk center behind the origin, intersect the open disk only if the origin lies inside it.
abbrev Through (u v r : Int) : Prop := -r < v ∧ v < r ∧ (0 ≤ u ∨ u*u + v*v < r*r)

abbrev Passes (w : World) (p : Pick) : Prop := Through (along w p).1 (along w p).2 w.radius

abbrev First (w : World) := (w.tileAlongNorthSouth, w.bores)
abbrev Second (w : World) := (w.pocketsAlongNorthSouth, w.post)
def Third (w : World) : List FlatPoint := allPicks.map w.markers

structure MarkerBands where
  forward : Interval
  lateral : Interval
  radius : Interval

structure Evidence where
  earTurns : List Turn
  boreTurns : List Turn
  marker : Pick → MarkerBands

def sourceTurns (e : Evidence) : List Turn := turns.filter fun q =>
  e.earTurns.contains q && e.boreTurns.contains q

structure Admissible (e : Evidence) (w : World) : Prop where
  ears : w.installed ∈ e.earTurns
  bores : w.installed ∈ e.boreTurns
  bounds : ∀ p, (e.marker p).forward.Contains (along w p).1 ∧
    (e.marker p).lateral.Contains (along w p).2 ∧ (e.marker p).radius.Contains w.radius

abbrev SourceHit (b : MarkerBands) : Prop :=
  0 < b.forward.lo ∧ -b.radius.lo < b.lateral.lo ∧ b.lateral.hi < b.radius.lo

abbrev SourceMiss (b : MarkerBands) : Prop :=
  0 ≤ b.radius.lo ∧
    (b.forward.hi ≤ -b.radius.hi ∨ b.radius.hi ≤ b.lateral.lo ∨ b.lateral.hi ≤ -b.radius.hi)

end TileArcade
