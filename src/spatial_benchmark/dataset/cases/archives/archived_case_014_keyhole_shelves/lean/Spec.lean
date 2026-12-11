import SpatialProofs

namespace KeyholeShelves

open SpatialProofs

abbrev Option := Fin 4

structure Travel (α : Type) where
  west : α
  east : α

structure Scene (α : Type) where
  shelf : Option → Travel α

abbrev World := Scene Int
abbrev Observation := Scene Interval

def CanWithin (w : World) (k : Option) (allowance : Int) : Prop :=
  let t := w.shelf k
  max (-202) (max (t.west - allowance) (t.east - allowance)) ≤
  min 202 (min (t.west + allowance) (t.east + allowance))

instance (w : World) (k : Option) (r : Int) : Decidable (CanWithin w k r) := by
  unfold CanWithin
  infer_instance

def At (w : World) (k : Option) (s r : Int) : Prop :=
  -202 ≤ s ∧ s ≤ 202 ∧
  (w.shelf k).west - r ≤ s ∧ s ≤ (w.shelf k).west + r ∧
  (w.shelf k).east - r ≤ s ∧ s ≤ (w.shelf k).east + r

def WestSeen (e : Observation) (w : World) : Prop := ∀ k, (e.shelf k).west.Contains (w.shelf k).west
def EastSeen (e : Observation) (w : World) : Prop := ∀ k, (e.shelf k).east.Contains (w.shelf k).east
def Admits (e : Observation) (w : World) : Prop := WestSeen e w ∧ EastSeen e w

def swapVisibleNames (k : Option) : Option := if k = 1 then 2 else if k = 2 then 1 else k

def RetainedPhysicalRows (e : Observation) (w : World) : Prop :=
  ∀ k, (e.shelf k).west.Contains (w.shelf (swapVisibleNames k)).west ∧
       (e.shelf k).east.Contains (w.shelf (swapVisibleNames k)).east

def Predicts (e : Observation) (k : Option) (s : Int) : Prop :=
  0 ≤ s ∧ s ≤ 202 ∧
  (e.shelf k).west.hi - 18 ≤ s ∧ s ≤ (e.shelf k).west.lo + 18 ∧
  (e.shelf k).east.hi - 18 ≤ s ∧ s ≤ (e.shelf k).east.lo + 18

instance (e : Observation) (k : Option) (s : Int) : Decidable (Predicts e k s) := by
  unfold Predicts
  infer_instance

def TooFar (e : Observation) (k : Option) : Prop :=
  (e.shelf k).west.hi + 27 < (e.shelf k).east.lo - 27 ∨
  (e.shelf k).east.hi + 27 < (e.shelf k).west.lo - 27

instance (e : Observation) (k : Option) : Decidable (TooFar e k) := by
  unfold TooFar
  infer_instance

def ShankFree (required actual : Int) : Prop :=
  (0 ≤ actual ∧ actual + 8 ≤ required) ∨
  (required - 32 ≤ actual ∧ actual ≤ required + 32)

def MovementFree (w : World) (k : Option) (actual : Int) : Prop :=
  -202 ≤ actual ∧ actual ≤ 202 ∧
  ShankFree (w.shelf k).west actual ∧ ShankFree (w.shelf k).east actual

end KeyholeShelves
