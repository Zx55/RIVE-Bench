import SpatialProofs

namespace ShrinkPrint

open SpatialProofs (Interval)

def K : Int := 1000000

def InBand (s : Interval) (d n : Int) : Prop :=
  s.lo * d ≤ n ∧ n ≤ s.hi * d

instance (s : Interval) (d n : Int) : Decidable (InBand s d n) := by
  unfold InBand
  infer_instance

def addI (a b : Interval) : Interval := ⟨a.lo + b.lo, a.hi + b.hi⟩

def subI (a b : Interval) : Interval := ⟨a.lo - b.hi, a.hi - b.lo⟩

def scaleI (n : Int) (a : Interval) : Interval := ⟨n * a.lo, n * a.hi⟩

def mulI (a b : Interval) : Interval :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

structure Vec (α : Type) where
  x : α
  y : α
  deriving DecidableEq

structure Side (α : Type) where
  normal : Vec α
  half : α
  deriving DecidableEq

structure Entry (α : Type) where
  dotCenter : Vec α
  radius : α
  panelCenter : Vec α
  sides : Fin 4 → Side α

structure Trial (α : Type) where
  factors : Vec α
  entries : Fin 4 → Entry α

/-- In the common material axes, lengths are in micrometres and normalized
    coefficients are in millionths. Every entry may lie on any rational grid. -/
structure World where
  den : Int
  trial : Trial Int

abbrev Evidence := Trial Interval

def Vec.Holds (b : Vec Interval) (d : Int) (p : Vec Int) : Prop :=
  InBand b.x d p.x ∧ InBand b.y d p.y

instance (b : Vec Interval) (d : Int) (p : Vec Int) : Decidable (b.Holds d p) := by
  unfold Vec.Holds
  infer_instance

def Side.Holds (b : Side Interval) (d : Int) (p : Side Int) : Prop :=
  b.normal.Holds d p.normal ∧ InBand b.half d p.half

instance (b : Side Interval) (d : Int) (p : Side Int) : Decidable (b.Holds d p) := by
  unfold Side.Holds
  infer_instance

def Entry.Holds (b : Entry Interval) (d : Int) (p : Entry Int) : Prop :=
  b.dotCenter.Holds d p.dotCenter ∧ InBand b.radius d p.radius ∧
  b.panelCenter.Holds d p.panelCenter ∧ ∀ j, (b.sides j).Holds d (p.sides j)

instance (b : Entry Interval) (d : Int) (p : Entry Int) : Decidable (b.Holds d p) := by
  unfold Entry.Holds
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧ e.factors.Holds w.den w.trial.factors ∧
    ∀ i, (e.entries i).Holds w.den (w.trial.entries i)

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

def sideValid (d : Int) (s : Side Int) : Prop :=
  0 < s.half ∧ s.normal.x*s.normal.x + s.normal.y*s.normal.y = (K*d)*(K*d)

instance (d : Int) (s : Side Int) : Decidable (sideValid d s) := by
  unfold sideValid
  infer_instance

def Physical (w : World) : Prop :=
  let g := w.trial.factors
  0 < w.den ∧ 0 < g.x ∧ g.x < K*w.den ∧ 0 < g.y ∧ g.y < K*w.den ∧
  ∀ i, let p := w.trial.entries i
       0 < p.radius ∧ (∀ j, sideValid w.den (p.sides j)) ∧
       (p.sides 0).normal.x = -(p.sides 1).normal.x ∧
       (p.sides 0).normal.y = -(p.sides 1).normal.y ∧
       (p.sides 2).normal.x = -(p.sides 3).normal.x ∧
       (p.sides 2).normal.y = -(p.sides 3).normal.y ∧
       (p.sides 0).normal.x*(p.sides 2).normal.x + (p.sides 0).normal.y*(p.sides 2).normal.y = 0 ∧
       (p.sides 0).half = (p.sides 1).half ∧ (p.sides 2).half = (p.sides 3).half

instance (w : World) : Decidable (Physical w) := by
  unfold Physical
  infer_instance

def shift (d f p c : Int) : Int := f*p - (K*c)*d

def distance (w : World) (i j : Fin 4) : Int :=
  let a := w.trial.entries i
  let n := (a.sides j).normal
  let f := w.trial.factors
  ((K*K*(a.sides j).half)*w.den)*w.den -
    (shift w.den f.x a.dotCenter.x a.panelCenter.x * n.x +
     shift w.den f.y a.dotCenter.y a.panelCenter.y * n.y)

def square (a : Int) : Int := a*a

def supportSq (w : World) (i j : Fin 4) : Int :=
  let a := w.trial.entries i
  let n := (a.sides j).normal
  let f := w.trial.factors
  square ((a.radius*f.x)*n.x) + square ((a.radius*f.y)*n.y)

/-- The signed distance and complete support of the affine image of the disc
    are scaled identically. A negative signed distance cannot pass by squaring. -/
def SideAllows (w : World) (i j : Fin 4) : Prop :=
  0 ≤ distance w i j ∧ supportSq w i j ≤ square (distance w i j)

instance (w : World) (i j : Fin 4) : Decidable (SideAllows w i j) := by
  unfold SideAllows
  infer_instance

def Fits (w : World) (i : Fin 4) : Prop :=
  ∀ j, SideAllows w i j

instance (w : World) (i : Fin 4) : Decidable (Fits w i) := by
  unfold Fits
  infer_instance

def shiftI (f p c : Interval) : Interval :=
  subI (mulI f p) (scaleI K c)

def distanceI (e : Evidence) (i j : Fin 4) : Interval :=
  let a := e.entries i
  let n := (a.sides j).normal
  let f := e.factors
  subI (scaleI (K*K) (a.sides j).half)
    (addI (mulI (shiftI f.x a.dotCenter.x a.panelCenter.x) n.x)
          (mulI (shiftI f.y a.dotCenter.y a.panelCenter.y) n.y))

def squareI (a : Interval) : Interval := mulI a a

def supportI (e : Evidence) (i j : Fin 4) : Interval :=
  let a := e.entries i
  let n := (a.sides j).normal
  let f := e.factors
  addI (squareI (mulI (mulI a.radius f.x) n.x))
       (squareI (mulI (mulI a.radius f.y) n.y))

def guardedIn (e : Evidence) (i j : Fin 4) : Prop :=
  0 ≤ (distanceI e i j).lo ∧ (supportI e i j).hi ≤ (squareI (distanceI e i j)).lo

instance (e : Evidence) (i j : Fin 4) : Decidable (guardedIn e i j) := by
  unfold guardedIn
  infer_instance

def guardedOut (e : Evidence) (i j : Fin 4) : Prop :=
  (distanceI e i j).hi < 0 ∨ (squareI (distanceI e i j)).hi < (supportI e i j).lo

instance (e : Evidence) (i j : Fin 4) : Decidable (guardedOut e i j) := by
  unfold guardedOut
  infer_instance

/-- Explicit unheated ink point outside a receiver after scaling.
    Offset coordinates have denominator den × refinement. -/
def OutsidePoint (w : World) (i j : Fin 4) (x y refinement : Int) : Prop :=
  let a := w.trial.entries i
  let n := (a.sides j).normal
  let f := w.trial.factors
  0 < refinement ∧ square x + square y ≤ square (a.radius * refinement) ∧
  distance w i j * refinement < (x*f.x)*n.x + (y*f.y)*n.y

instance (w : World) (i j : Fin 4) (x y refinement : Int) :
    Decidable (OutsidePoint w i j x y refinement) := by
  unfold OutsidePoint
  infer_instance

def samePrint (a b : Evidence) (i : Fin 4) : Prop :=
  (a.entries i).dotCenter = (b.entries i).dotCenter ∧
  (a.entries i).radius = (b.entries i).radius

instance (a b : Evidence) (i : Fin 4) : Decidable (samePrint a b i) := by
  unfold samePrint
  infer_instance

def sameReceiver (a b : Evidence) (i : Fin 4) : Prop :=
  (a.entries i).panelCenter = (b.entries i).panelCenter ∧
  ∀ j, (a.entries i).sides j = (b.entries i).sides j

instance (a b : Evidence) (i : Fin 4) : Decidable (sameReceiver a b i) := by
  unfold sameReceiver
  infer_instance

def heldRoles (skip : Nat) (a b : Evidence) : Prop :=
  (skip ≠ 1 → a.factors.x = b.factors.x) ∧
  (skip ≠ 2 → a.factors.y = b.factors.y) ∧
  (skip ≠ 3 → ∀ i, samePrint a b i) ∧
  (skip ≠ 4 → sameReceiver a b 0 ∧ sameReceiver a b 1) ∧
  (skip ≠ 5 → sameReceiver a b 2 ∧ sameReceiver a b 3)

instance (skip : Nat) (a b : Evidence) : Decidable (heldRoles skip a b) := by
  unfold heldRoles
  infer_instance

end ShrinkPrint
