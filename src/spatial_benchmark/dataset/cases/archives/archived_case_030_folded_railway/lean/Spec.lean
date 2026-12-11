import SpatialProofs

namespace FoldedRailway

open SpatialProofs

abbrev Lane := Fin 2
abbrev Option := Fin 4

structure Tip (α : Type) where
  lateral : α
  localSlope : α

structure Scene (α : Type) where
  west : Lane → Tip α
  east : Lane → Tip α
  swapWestNames : Bool

abbrev World := Scene Int
abbrev Observation := Scene Interval

def westLane (swap : Bool) (k : Option) : Lane :=
  if (k = 0 ∨ k = 2) then (if swap then 1 else 0) else (if swap then 0 else 1)

def eastLane (k : Option) : Lane := if (k = 0 ∨ k = 1) then 0 else 1

def wordPair (s : Scene α) (k : Option) : Tip α × Tip α :=
  (s.west (westLane s.swapWestNames k), s.east (eastLane k))

def worldSlope (east : Bool) (localM : Int) : Int := if east then -localM else localM

def crossTerm (w e : Int) : Int := worldSlope false w - worldSlope true e

def dotTerm (w e : Int) : Int := 1000000 + worldSlope false w * worldSlope true e

abbrev lateralToleranceMm : Int := 12

def Aligned (w e : Int) : Prop :=
  -lateralToleranceMm < w - e ∧ w - e < lateralToleranceMm

instance (w e : Int) : Decidable (Aligned w e) := by
  unfold Aligned
  infer_instance

def SmoothEnough (w e : Int) : Prop :=
  0 < dotTerm w e ∧
  -(176 * dotTerm w e) < 1000000 * crossTerm w e ∧
  1000000 * crossTerm w e < 176 * dotTerm w e

instance (w e : Int) : Decidable (SmoothEnough w e) := by
  unfold SmoothEnough
  infer_instance

def Fits (world : World) (k : Option) : Prop :=
  let (w, e) := wordPair world k
  Aligned w.lateral e.lateral ∧ SmoothEnough w.localSlope e.localSlope

instance (w : World) (k : Option) : Decidable (Fits w k) := by
  unfold Fits
  infer_instance

def TipSeen (bounds : Tip Interval) (tip : Tip Int) : Prop :=
  bounds.lateral.Contains tip.lateral ∧ bounds.localSlope.Contains tip.localSlope

def WestSeen (obs : Observation) (w : World) : Prop := ∀ i, TipSeen (obs.west i) (w.west i)
def EastSeen (obs : Observation) (w : World) : Prop := ∀ i, TipSeen (obs.east i) (w.east i)

def NamesSeen (obs : Observation) (w : World) : Prop := obs.swapWestNames = w.swapWestNames

def Admits (obs : Observation) (w : World) : Prop := WestSeen obs w ∧ EastSeen obs w ∧ NamesSeen obs w

def PositionFits (a b : Interval) : Prop :=
  -lateralToleranceMm < a.lo - b.hi ∧ a.hi - b.lo < lateralToleranceMm

instance (a b : Interval) : Decidable (PositionFits a b) := by
  unfold PositionFits
  infer_instance

def PositionMisses (a b : Interval) : Prop :=
  a.hi + lateralToleranceMm ≤ b.lo ∨ b.hi + lateralToleranceMm ≤ a.lo

instance (a b : Interval) : Decidable (PositionMisses a b) := by
  unfold PositionMisses
  infer_instance

def DirectionFits (a b : Interval) : Prop :=
  0 ≤ a.lo ∧ b.hi ≤ 0 ∧ -176 < a.lo + b.lo ∧ a.hi + b.hi < 176

instance (a b : Interval) : Decidable (DirectionFits a b) := by
  unfold DirectionFits
  infer_instance

def DirectionKinks (a b : Interval) : Prop := 0 ≤ a.lo ∧ 0 ≤ b.lo ∧ 177 ≤ a.lo + b.lo

instance (a b : Interval) : Decidable (DirectionKinks a b) := by
  unfold DirectionKinks
  infer_instance

end FoldedRailway
