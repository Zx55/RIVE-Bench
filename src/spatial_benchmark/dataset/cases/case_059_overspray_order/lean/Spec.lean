import SpatialProofs

namespace Overspray

open SpatialProofs (Interval)

structure Rect (α : Type) where
  loX : α
  loY : α
  hiX : α
  hiY : α
  deriving DecidableEq

structure Disc (α : Type) where
  x : α
  y : α
  radius : α
  deriving DecidableEq

structure Scene (α : Type) where
  onTop : Fin 3 → Bool
  parts : Fin 3 → Fin 3 → Rect α
  print : Fin 4 → Disc α

structure World where
  den : Int
  scene : Scene Int

abbrev Evidence := Scene Interval

def InBand (s : Interval) (d n : Int) : Prop := s.lo*d ≤ n ∧ n ≤ s.hi*d

instance (s : Interval) (d n : Int) : Decidable (InBand s d n) := by
  unfold InBand
  infer_instance

def addI (a b : Interval) : Interval := ⟨a.lo+b.lo,a.hi+b.hi⟩

def subI (a b : Interval) : Interval := ⟨a.lo-b.hi,a.hi-b.lo⟩

def mulI (a b : Interval) : Interval :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

def Rect.Holds (a : Rect Interval) (d : Int) (b : Rect Int) : Prop :=
  InBand a.loX d b.loX ∧ InBand a.loY d b.loY ∧ InBand a.hiX d b.hiX ∧ InBand a.hiY d b.hiY

instance (a : Rect Interval) (d : Int) (b : Rect Int) : Decidable (a.Holds d b) := by
  unfold Rect.Holds
  infer_instance

def Disc.Holds (a : Disc Interval) (d : Int) (b : Disc Int) : Prop :=
  InBand a.x d b.x ∧ InBand a.y d b.y ∧ InBand a.radius d b.radius

instance (a : Disc Interval) (d : Int) (b : Disc Int) : Decidable (a.Holds d b) := by
  unfold Disc.Holds
  infer_instance

def Physical (w : World) : Prop :=
  0 < w.den ∧
  (∀ i, 0 < (w.scene.print i).radius) ∧
  (∀ p q, let r := w.scene.parts p q
          r.loX < r.hiX ∧ r.loY < r.hiY)

instance (w : World) : Decidable (Physical w) := by
  unfold Physical
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧ (∀ c, e.onTop c = w.scene.onTop c) ∧
  (∀ c r, (e.parts c r).Holds w.den (w.scene.parts c r)) ∧
  (∀ i, (e.print i).Holds w.den (w.scene.print i))

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

structure Point where
  den : Int
  x : Int
  y : Int

def sq (x : Int) : Int := x*x

def diskAt (w : World) (i : Fin 4) (p : Point) : Prop :=
  let s := w.scene.print i
  sq (p.x*w.den - s.x*p.den) + sq (p.y*w.den - s.y*p.den) ≤ sq (s.radius*p.den)

def rectAt (w : World) (c r : Fin 3) (p : Point) : Prop :=
  let box := w.scene.parts c r
  box.loX*p.den ≤ p.x*w.den ∧ p.x*w.den ≤ box.hiX*p.den ∧
  box.loY*p.den ≤ p.y*w.den ∧ p.y*w.den ≤ box.hiY*p.den

def covered (w : World) (p : Point) : Prop :=
  ∃ c r, w.scene.onTop c = true ∧ rectAt w c r p

def Hidden (w : World) (i : Fin 4) : Prop :=
  ∀ p, 0 < p.den → diskAt w i p → covered w p

def leftGuard (e : Evidence) (i : Fin 4) (c : Fin 3) (split : Int) : Prop :=
  let d := e.print i
  let t := e.parts c 0
  e.onTop c = true ∧ t.loX.hi ≤ d.x.lo - d.radius.hi ∧
  t.loY.hi ≤ d.y.lo - d.radius.hi ∧ d.y.hi+d.radius.hi ≤ t.hiY.lo ∧
  split ≤ t.hiX.lo

def rightGuard (e : Evidence) (i : Fin 4) (c : Fin 3) (split : Int) : Prop :=
  let d := e.print i
  let t := e.parts c 0
  e.onTop c = true ∧ d.x.hi + d.radius.hi ≤ t.hiX.lo ∧
  t.loY.hi ≤ d.y.lo - d.radius.hi ∧ d.y.hi+d.radius.hi ≤ t.hiY.lo ∧
  t.loX.hi ≤ split

instance (e : Evidence) (i : Fin 4) (c : Fin 3) (split : Int) :
    Decidable (leftGuard e i c split) := by
  unfold leftGuard
  infer_instance

instance (e : Evidence) (i : Fin 4) (c : Fin 3) (split : Int) :
    Decidable (rightGuard e i c split) := by
  unfold rightGuard
  infer_instance

def deltaI (x : Int) (s : Interval) : Interval := ⟨x-s.hi,x-s.lo⟩

def witnessIn (e : Evidence) (i : Fin 4) (x y : Int) : Prop :=
  let d := e.print i
  let u := deltaI x d.x
  let v := deltaI y d.y
  (addI (mulI u u) (mulI v v)).hi < (mulI d.radius d.radius).lo

instance (e : Evidence) (i : Fin 4) (x y : Int) : Decidable (witnessIn e i x y) := by
  unfold witnessIn
  infer_instance

def missRect (e : Evidence) (c r : Fin 3) (x y : Int) : Prop :=
  let t := e.parts c r
  e.onTop c = false ∨ x < t.loX.lo ∨ t.hiX.hi < x ∨ y < t.loY.lo ∨ t.hiY.hi < y

instance (e : Evidence) (c r : Fin 3) (x y : Int) : Decidable (missRect e c r x y) := by
  unfold missRect
  infer_instance

def heldRoles (skip : Nat) (a b : Evidence) : Prop :=
  (skip ≠ 1 → a.onTop 0 = b.onTop 0) ∧
  (skip ≠ 2 → a.onTop 1 = b.onTop 1) ∧
  (skip ≠ 3 → a.onTop 2 = b.onTop 2) ∧
  (skip ≠ 4 → ∀ p q, a.parts p q = b.parts p q) ∧
  (skip ≠ 5 → ∀ i, a.print i = b.print i)

instance (skip : Nat) (a b : Evidence) : Decidable (heldRoles skip a b) := by
  unfold heldRoles
  infer_instance

end Overspray
