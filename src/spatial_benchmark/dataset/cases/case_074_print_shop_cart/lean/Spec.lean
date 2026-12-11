import SpatialProofs

namespace PrintCart

open SpatialProofs

abbrev Panel := Fin 3
abbrev Bay := Fin 3

structure Box where
  x : Interval
  y : Interval
  z : Interval

structure World where
  rank : Panel → Bay
  panel : Bay → Box
  body : Box
  handle : Box
  handleY : Int
  railEnd : Int

structure OrderWitness where
  near : Panel
  middle : Panel
  far : Panel

def Meet (a b : Interval) : Prop := a.lo < b.hi ∧ b.lo < a.hi

def shift (w : World) : Int := w.railEnd - w.body.y.lo

def movingBand (span : Interval) (travel : Int) : Interval :=
  ⟨span.lo + min 0 travel, span.hi + max 0 travel⟩

def Sweeps (box : Box) (t : Int) (obstacle : Box) : Prop :=
  Meet box.x obstacle.x ∧ Meet (movingBand box.y t) obstacle.y ∧ Meet box.z obstacle.z

def HitsBay (w : World) (bay : Bay) : Prop :=
  Sweeps w.body (shift w) (w.panel bay) ∨ Sweeps w.handle (shift w) (w.panel bay)

def Hits (w : World) (panel : Panel) : Prop := HitsBay w (w.rank panel)

def NoHit (w : World) : Prop := ¬ Hits w 0 ∧ ¬ Hits w 1 ∧ ¬ Hits w 2

instance (w : World) (panel : Panel) : Decidable (Hits w panel) := by
  unfold Hits HitsBay Sweeps Meet
  infer_instance

instance (w : World) : Decidable (NoHit w) := by
  unfold NoHit
  infer_instance

def FirstPair (w : World) (order : OrderWitness) : Prop :=
  (w.rank order.near).val < (w.rank order.middle).val

def SecondPair (w : World) (order : OrderWitness) : Prop :=
  (w.rank order.middle).val < (w.rank order.far).val

-- The chassis stays laterally outside the panels. The reverse run leaves the
-- two deeper bays ahead of the handle and moves a solid bar through the first.
def SeenPlan (w : World) : Prop :=
  (w.panel 0).x.hi < w.body.x.lo ∧ (w.panel 1).x.hi < w.body.x.lo ∧
  (w.panel 2).x.hi < w.body.x.lo ∧ shift w < 0 ∧
  w.handle.y.hi < (w.panel 1).y.lo ∧ w.handle.y.hi < (w.panel 2).y.lo ∧
  Meet w.handle.x (w.panel 0).x ∧
  w.handle.y.Contains w.handleY ∧ (w.panel 0).y.lo ≤ (w.panel 0).y.hi ∧
  w.handleY + shift w < (w.panel 0).y.lo ∧ (w.panel 0).y.hi < w.handleY

def SeenHeight (w : World) : Prop := Meet w.handle.z (w.panel 0).z

def SeenRun (w : World) : Prop := SeenPlan w ∧ SeenHeight w

def Admits (o : OrderWitness) (w : World) : Prop :=
  FirstPair w o ∧ SecondPair w o ∧ SeenRun w

end PrintCart
