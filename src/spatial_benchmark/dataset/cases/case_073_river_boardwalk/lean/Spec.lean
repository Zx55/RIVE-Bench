import SpatialProofs

namespace RiverBoardwalk
open SpatialProofs

inductive Key where
  | a | b | c | d
  deriving DecidableEq

structure Location where
  x : Int
  y : Int
  z : Int

structure Station where
  landing : Location
  eye : Location
  screenY : Int
  left : Int
  right : Int
  floor : Int
  top : Int

structure World where
  start : Location
  run : Location
  site : Key → Station
  boats : Key → Location × Location

def follows (w : World) (k : Key) : Prop :=
  let s := (w.site k).landing
  (s.x - w.start.x) * w.run.y = w.run.x * (s.y - w.start.y) ∧
  (s.z - w.start.z) * w.run.y = w.run.z * (s.y - w.start.y)

instance (w : World) (k : Key) : Decidable (follows w k) := by
  unfold follows
  infer_instance

def crossX (s p : Location) (atY : Int) : Int :=
  s.x * (p.y - atY) + p.x * (atY - s.y)

def crossZ (s p : Location) (atY : Int) : Int :=
  s.z * (p.y - atY) + p.z * (atY - s.y)

def across (s : Station) (y : Int) (p : Location) : Bool :=
  let t := p.y - s.eye.y
  decide (
    s.eye.y < y ∧ y < p.y ∧
    s.left * t < crossX s.eye p y ∧ crossX s.eye p y < s.right * t ∧
    s.floor * t < crossZ s.eye p y ∧ crossZ s.eye p y < s.top * t
  )

def atBothFaces (s : Station) (test : Int → Location → Bool)
    (ends : Location × Location) : Bool :=
  [s.screenY - 82, s.screenY + 82].all (fun y => test y ends.1 && test y ends.2)

def avoidsOther (s o : Station) (ends : Location × Location) : Bool :=
  if o.screenY ≤ s.eye.y then true
  else
    atBothFaces o (fun y p => decide (crossZ s.eye p y > o.top * (p.y - s.eye.y))) ends ||
    atBothFaces o (fun y p => decide (crossX s.eye p y < (o.landing.x - 1450) * (p.y - s.eye.y))) ends ||
    atBothFaces o (fun y p => decide ((o.landing.x + 1450) * (p.y - s.eye.y) < crossX s.eye p y)) ends

def worldOption (w : World) (k c : Key) : Prop :=
  follows w k ∧
    atBothFaces (w.site k) (across (w.site k)) (w.boats c) = true ∧
    ([Key.a, .b, .c, .d].all (fun j =>
      if j = k then true else avoidsOther (w.site k) (w.site j) (w.boats c))) = true

instance (w : World) (k c : Key) : Decidable (worldOption w k c) := by
  unfold worldOption
  infer_instance

structure Cuts (T : Type) where
  minX : T
  maxX : T
  minZ : T
  maxZ : T
  left : T
  right : T
  floor : T
  top : T
  farZ : T
  farTop : T

def CutFits (b : Cuts Interval) (v : Cuts Int) : Prop :=
  b.minX.Contains v.minX ∧ b.maxX.Contains v.maxX ∧
  b.minZ.Contains v.minZ ∧ b.maxZ.Contains v.maxZ ∧
  b.left.Contains v.left ∧ b.right.Contains v.right ∧
  b.floor.Contains v.floor ∧ b.top.Contains v.top ∧
  b.farZ.Contains v.farZ ∧ b.farTop.Contains v.farTop

def Clear (v : Cuts Int) : Prop :=
  v.left < v.minX ∧ v.maxX < v.right ∧ v.floor < v.minZ ∧ v.maxZ < v.top ∧ v.farTop < v.farZ

def overlaps (a b : Interval) : Prop := a.lo ≤ b.hi ∧ b.lo ≤ a.hi

structure Evidence where
  grade : Interval
  heading : Interval
  arrivals : Key → Interval × Interval
  ring : Key
  visible : Key → Cuts Interval

structure PhotoWorld where
  arrived : Key
  cuts : Key → Key → Cuts Int

def MatchesStation (e : Evidence) (k : Key) : Prop :=
  overlaps e.grade (e.arrivals k).1 ∧ overlaps e.heading (e.arrivals k).2

instance (e : Evidence) (k : Key) : Decidable (MatchesStation e k) := by
  unfold MatchesStation overlaps
  infer_instance

def Admits (e : Evidence) (w : PhotoWorld) : Prop :=
  MatchesStation e w.arrived ∧ ∀ canoe, CutFits (e.visible canoe) (w.cuts e.ring canoe)

def photoOption (w : PhotoWorld) (canoe : Key) : Prop :=
  Clear (w.cuts w.arrived canoe)

end RiverBoardwalk
