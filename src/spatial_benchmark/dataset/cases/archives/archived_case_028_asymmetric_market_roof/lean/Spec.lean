import SpatialProofs

namespace MarketRoof

open SpatialProofs

abbrev Site := Fin 4

structure Plane (α : Type) where
  intercept : α
  rate : α

structure Rack (α : Type) where
  left : α
  right : α
  height : α

structure Scene (α : Type) where
  rising : Plane α
  falling : Plane α
  rack : Site → Rack α

abbrev World := Scene Int
abbrev Observation := Scene Interval

def riseAt (w : World) (x : Int) : Int := 12000 * w.rising.intercept + w.rising.rate * x
def fallAt (w : World) (x : Int) : Int := 12000 * w.falling.intercept + w.falling.rate * (4800 - x)

def Fits (w : World) (k : Site) : Prop :=
  12000 * (w.rack k).height < riseAt w (w.rack k).left ∧
  12000 * (w.rack k).height < fallAt w (w.rack k).right

instance (w : World) (k : Site) : Decidable (Fits w k) := by
  unfold Fits
  infer_instance

def PlaneSeen (b : Plane Interval) (p : Plane Int) : Prop :=
  b.intercept.Contains p.intercept ∧ b.rate.Contains p.rate

def HeightsSeen (e : Observation) (w : World) : Prop :=
  ∀ k, (e.rack k).height.Contains (w.rack k).height

def PlacementsSeen (e : Observation) (w : World) : Prop :=
  ∀ k, (e.rack k).left.Contains (w.rack k).left ∧ (e.rack k).right.Contains (w.rack k).right

def Admits (e : Observation) (w : World) : Prop :=
  PlaneSeen e.rising w.rising ∧ PlaneSeen e.falling w.falling ∧ HeightsSeen e w ∧ PlacementsSeen e w

def slopePositive (e : Observation) (k : Site) : Prop :=
  0 ≤ e.rising.rate.lo ∧ 0 ≤ e.falling.rate.lo ∧ 0 ≤ (e.rack k).left.lo ∧ (e.rack k).right.hi ≤ 4800

instance (e : Observation) (k : Site) : Decidable (slopePositive e k) := by
  unfold slopePositive
  infer_instance

def riseBand (e : Observation) (k : Site) : Interval :=
  ⟨12000 * e.rising.intercept.lo + e.rising.rate.lo * (e.rack k).left.lo,
   12000 * e.rising.intercept.hi + e.rising.rate.hi * (e.rack k).left.hi⟩

def fallBand (e : Observation) (k : Site) : Interval :=
  ⟨12000 * e.falling.intercept.lo + e.falling.rate.lo * (4800 - (e.rack k).right.hi),
   12000 * e.falling.intercept.hi + e.falling.rate.hi * (4800 - (e.rack k).right.lo)⟩

end MarketRoof
