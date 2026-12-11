import SpatialProofs

namespace GardenWalkAscent

open SpatialProofs

abbrev Route := Fin 4

structure Runs (α : Type) where
  a : α
  b : α
  c : α
  d : α

structure Walk (α : Type) where
  first : Runs α
  last : Runs α

abbrev World := Route → Walk Int
abbrev Observation := Route → Walk Interval

def up (a : Int) : Int := max 0 a
def ascent (r : Runs Int) : Int := up r.a + up r.b + up r.c + up r.d
def total (p : Walk Int) : Int := ascent p.first + ascent p.last
def less (w : World) (a b : Route) : Prop := total (w a) < total (w b)

instance (w : World) (a b : Route) : Decidable (less w a b) := by
  unfold less
  infer_instance

def RunsSeen (e : Runs Interval) (a : Runs Int) : Prop :=
  e.a.Contains a.a ∧ e.b.Contains a.b ∧ e.c.Contains a.c ∧ e.d.Contains a.d

def FirstSeen (e : Observation) (w : World) : Prop := ∀ k, RunsSeen (e k).first (w k).first
def LastSeen (e : Observation) (w : World) : Prop := ∀ k, RunsSeen (e k).last (w k).last
def Admits (e : Observation) (w : World) : Prop := FirstSeen e w ∧ LastSeen e w

def low (r : Runs Interval) : Int := up r.a.lo + up r.b.lo + up r.c.lo + up r.d.lo
def high (r : Runs Interval) : Int := up r.a.hi + up r.b.hi + up r.c.hi + up r.d.hi

def Separated (e : Observation) (a b : Route) : Prop :=
  high (e a).first + high (e a).last < low (e b).first + low (e b).last

instance (e : Observation) (a b : Route) : Decidable (Separated e a b) := by
  unfold Separated
  infer_instance

def swapSigns (k : Route) : Route := if k = 2 then 3 else if k = 3 then 2 else k

def PhysicalRowsSeen (e : Observation) (w : World) : Prop :=
  ∀ k, RunsSeen (e k).first (w (swapSigns k)).first ∧ RunsSeen (e k).last (w (swapSigns k)).last

end GardenWalkAscent
