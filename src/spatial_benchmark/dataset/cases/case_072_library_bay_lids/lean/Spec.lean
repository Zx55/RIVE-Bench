import SpatialProofs

namespace LibraryLids

open SpatialProofs

abbrev Item := Fin 4

structure Footprint (α : Type) where
  left : α
  right : α
  near : α
  far : α

structure Scene (α : Type) where
  front : α
  rear : α
  item : Item → Footprint α

abbrev World := Scene Int
abbrev Observation := Scene Interval

def cut (front rear y : Int) : Int := front * (900 - y) + rear * y

def halfGap : Int := 12

def leftOfCut (w : World) (k : Item) (y : Int) : Prop :=
  900 * ((w.item k).left + halfGap) < cut w.front w.rear y

def rightOfCut (w : World) (k : Item) (y : Int) : Prop :=
  cut w.front w.rear y < 900 * ((w.item k).right - halfGap)

-- A line takes its minimum and maximum over a rectangle at corners.
def Bridges (w : World) (k : Item) : Prop :=
  (leftOfCut w k (w.item k).near ∨ leftOfCut w k (w.item k).far) ∧
  (rightOfCut w k (w.item k).near ∨ rightOfCut w k (w.item k).far)

instance (w : World) (k : Item) : Decidable (Bridges w k) := by
  unfold Bridges leftOfCut rightOfCut
  infer_instance

def BodyFits (b : Footprint Interval) (p : Footprint Int) : Prop :=
  b.left.Contains p.left ∧ b.right.Contains p.right ∧
  b.near.Contains p.near ∧ b.far.Contains p.far ∧
  0 ≤ p.near ∧ p.far ≤ 900 ∧ p.near ≤ p.far

def Admits (o : Observation) (w : World) : Prop :=
  o.front.Contains w.front ∧ o.rear.Contains w.rear ∧ ∀ k, BodyFits (o.item k) (w.item k)

def cutBand (o : Observation) (y : Interval) : Interval :=
  ⟨min (cut o.front.lo o.rear.lo y.lo) (cut o.front.lo o.rear.lo y.hi),
    max (cut o.front.hi o.rear.hi y.lo) (cut o.front.hi o.rear.hi y.hi)⟩

end LibraryLids
