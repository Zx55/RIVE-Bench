import SpatialProofs

namespace CafeRail
open SpatialProofs

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure XY where
  x : Int
  y : Int

structure Footprint where
  west : Int
  east : Int
  south : Int
  north : Int

structure World where
  stud : XY
  socket : XY
  normal : XY
  tables : Mark → Footprint

def square (x : Int) : Int := x * x

def norm2 (p : XY) : Int := square p.x + square p.y

def increment (w : World) : Int := norm2 ⟨w.socket.x - w.stud.x, w.socket.y - w.stud.y⟩

def scale (w : World) : Int :=
  2 * (w.normal.x * (w.socket.x - w.stud.x) + w.normal.y * (w.socket.y - w.stud.y))

def scaledCenter (w : World) : XY :=
  ⟨w.stud.x * scale w + increment w * w.normal.x,
   w.stud.y * scale w + increment w * w.normal.y⟩

def normalized (w : World) (p : XY) : XY :=
  ⟨p.x * scale w - (scaledCenter w).x, p.y * scale w - (scaledCenter w).y⟩

def radius (w : World) : Int := norm2 (normalized w w.stud)

def genuineCircle (w : World) : Prop :=
  scale w > 0 ∧ radius w > 0 ∧ norm2 (normalized w w.socket) = radius w

instance (w : World) : Decidable (genuineCircle w) := by
  unfold genuineCircle
  infer_instance

def nearestAxis (low high : Int) : Int :=
  if low ≤ 0 ∧ 0 ≤ high then 0 else min (square low) (square high)

def farthestAxis (low high : Int) : Int := max (square low) (square high)

def intervalPositions (w : World) (k : Mark) : XY × XY :=
  let r := w.tables k
  (normalized w ⟨r.west, r.south⟩, normalized w ⟨r.east, r.north⟩)

def nearSquare (w : World) (k : Mark) : Int :=
  let (lo, hi) := intervalPositions w k
  nearestAxis lo.x hi.x + nearestAxis lo.y hi.y

def farSquare (w : World) (k : Mark) : Int :=
  let (lo, hi) := intervalPositions w k
  farthestAxis lo.x hi.x + farthestAxis lo.y hi.y

def worldOption (w : World) (k : Mark) : Prop :=
  farSquare w k < radius w ∨ radius w < nearSquare w k

instance (w : World) (k : Mark) : Decidable (worldOption w k) := by
  unfold worldOption
  infer_instance

structure Radial where
  near : Int
  far : Int

structure PhotoWorld where
  power : Mark → Radial

structure Evidence where
  near : Mark → Interval
  far : Mark → Interval

def Admits (e : Evidence) (w : PhotoWorld) : Prop :=
  ∀ t, (e.near t).Contains (w.power t).near ∧ (e.far t).Contains (w.power t).far

def option (w : PhotoWorld) (t : Mark) : Prop :=
  (w.power t).far < 0 ∨ 0 < (w.power t).near

end CafeRail
