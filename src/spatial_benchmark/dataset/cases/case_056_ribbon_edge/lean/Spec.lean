import SpatialProofs

namespace RibbonEdge

open SpatialProofs (Interval)

structure Clasp (α : Type) where
  otherSide : Bool
  x : α
  deriving DecidableEq

structure Pair (α : Type) where
  upper : Clasp α
  lower : Clasp α

structure Ribbon (α : Type) where
  span : α
  left : α
  right : α
  tape : α
  leftSwap : Bool
  rightSwap : Bool
  pairs : Fin 4 → Pair α

structure World where
  den : Int
  chart : Ribbon Int

abbrev Evidence := Ribbon Interval

def InBand (s : Interval) (d n : Int) : Prop := s.lo*d ≤ n ∧ n ≤ s.hi*d

instance (s : Interval) (d n : Int) : Decidable (InBand s d n) := by
  unfold InBand
  infer_instance

def Clasp.Holds (a : Clasp Interval) (d : Int) (b : Clasp Int) : Prop :=
  a.otherSide = b.otherSide ∧ InBand a.x d b.x

instance (a : Clasp Interval) (d : Int) (b : Clasp Int) : Decidable (a.Holds d b) := by
  unfold Clasp.Holds
  infer_instance

def Physical (w : World) : Prop :=
  0 < w.den ∧ 0 < w.chart.span ∧ 0 < w.chart.left ∧ 0 < w.chart.right ∧
  0 < w.chart.tape ∧ ∀ i, let g := w.chart.pairs i
     0 ≤ g.upper.x ∧ g.upper.x ≤ w.chart.span ∧
     0 ≤ g.lower.x ∧ g.lower.x ≤ w.chart.span

instance (w : World) : Decidable (Physical w) := by
  unfold Physical
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧
  InBand e.span w.den w.chart.span ∧
  InBand e.left w.den w.chart.left ∧ InBand e.right w.den w.chart.right ∧
  InBand e.tape w.den w.chart.tape ∧
  e.leftSwap = w.chart.leftSwap ∧ e.rightSwap = w.chart.rightSwap ∧
  ∀ i, (e.pairs i).upper.Holds w.den (w.chart.pairs i).upper ∧
       (e.pairs i).lower.Holds w.den (w.chart.pairs i).lower

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

def matchAt (a : Ribbon α) (i : Fin 4) (rightward : Bool) : Prop :=
  let g := a.pairs i
  Bool.xor g.upper.otherSide g.lower.otherSide = if rightward then a.rightSwap else a.leftSwap

instance (a : Ribbon α) (i : Fin 4) (rightward : Bool) : Decidable (matchAt a i rightward) := by
  unfold matchAt
  infer_instance

def leftLen (w : World) (i : Fin 4) : Int :=
  let p := w.chart.pairs i
  w.chart.left + p.upper.x + p.lower.x

def rightLen (w : World) (i : Fin 4) : Int :=
  let p := w.chart.pairs i
  w.chart.right + 2*w.chart.span - p.upper.x - p.lower.x

def fullLap (w : World) : Int :=
  w.chart.left + w.chart.right + 2*w.chart.span

/-- Each simple arc uses one return, or three alternating returns.
    A three-return arc arrives on the edge selected by the opposite short arc. -/
def Fits (w : World) (i : Fin 4) : Prop :=
  (matchAt w.chart i false ∧ leftLen w i ≤ w.chart.tape) ∨
  (matchAt w.chart i true ∧ rightLen w i ≤ w.chart.tape) ∨
  (matchAt w.chart i true ∧ leftLen w i + fullLap w ≤ w.chart.tape) ∨
  (matchAt w.chart i false ∧ rightLen w i + fullLap w ≤ w.chart.tape)

instance (w : World) (i : Fin 4) : Decidable (Fits w i) := by
  unfold Fits
  infer_instance

def leftI (e : Evidence) (i : Fin 4) : Interval :=
  let p := e.pairs i
  ⟨e.left.lo + p.upper.x.lo + p.lower.x.lo,
   e.left.hi + p.upper.x.hi + p.lower.x.hi⟩

def rightI (e : Evidence) (i : Fin 4) : Interval :=
  let p := e.pairs i
  ⟨e.right.lo + 2*e.span.lo - p.upper.x.hi - p.lower.x.hi,
   e.right.hi + 2*e.span.hi - p.upper.x.lo - p.lower.x.lo⟩

def guardIn (e : Evidence) (i : Fin 4) : Prop :=
  (matchAt e i false ∧ (leftI e i).hi ≤ e.tape.lo) ∨
  (matchAt e i true ∧ (rightI e i).hi ≤ e.tape.lo)

instance (e : Evidence) (i : Fin 4) : Decidable (guardIn e i) := by
  unfold guardIn
  infer_instance

def guardOut (e : Evidence) (i : Fin 4) : Prop :=
  (¬ matchAt e i false ∨ e.tape.hi < (leftI e i).lo) ∧
  (¬ matchAt e i true ∨ e.tape.hi < (rightI e i).lo) ∧
  e.tape.hi < 2*e.left.lo + e.right.lo + 2*e.span.lo ∧
  e.tape.hi < e.left.lo + 2*e.right.lo + 2*e.span.lo

instance (e : Evidence) (i : Fin 4) : Decidable (guardOut e i) := by
  unfold guardOut
  infer_instance

def heldRoles (skip : Nat) (a b : Evidence) : Prop :=
  a.span = b.span ∧
  (skip ≠ 1 → a.left = b.left ∧ a.leftSwap = b.leftSwap) ∧
  (skip ≠ 2 → a.right = b.right ∧ a.rightSwap = b.rightSwap) ∧
  (skip ≠ 3 → ∀ i, (a.pairs i).upper = (b.pairs i).upper) ∧
  (skip ≠ 4 → ∀ i, (a.pairs i).lower = (b.pairs i).lower) ∧
  (skip ≠ 5 → a.tape = b.tape)

instance (skip : Nat) (a b : Evidence) : Decidable (heldRoles skip a b) := by
  unfold heldRoles
  infer_instance

end RibbonEdge
