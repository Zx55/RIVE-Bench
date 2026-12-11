import SpatialProofs

namespace CeramicRefit

open SpatialProofs (Interval)

structure Order where
  a : Fin 4
  b : Fin 4
  c : Fin 4
  d : Fin 4
  deriving DecidableEq

def distinct (o : Order) : Prop :=
  o.a ≠ o.b ∧ o.a ≠ o.c ∧ o.a ≠ o.d ∧ o.b ≠ o.c ∧ o.b ≠ o.d ∧ o.c ≠ o.d

instance (o : Order) : Decidable (distinct o) := by
  unfold distinct
  infer_instance

def permutations : List Order :=
  [⟨0,1,2,3⟩, ⟨0,1,3,2⟩, ⟨0,2,1,3⟩, ⟨0,2,3,1⟩, ⟨0,3,1,2⟩, ⟨0,3,2,1⟩,
   ⟨1,0,2,3⟩, ⟨1,0,3,2⟩, ⟨1,2,0,3⟩, ⟨1,2,3,0⟩, ⟨1,3,0,2⟩, ⟨1,3,2,0⟩,
   ⟨2,0,1,3⟩, ⟨2,0,3,1⟩, ⟨2,1,0,3⟩, ⟨2,1,3,0⟩, ⟨2,3,0,1⟩, ⟨2,3,1,0⟩,
   ⟨3,0,1,2⟩, ⟨3,0,2,1⟩, ⟨3,1,0,2⟩, ⟨3,1,2,0⟩, ⟨3,2,0,1⟩, ⟨3,2,1,0⟩]

theorem enumerateDistinct :
    ∀ a b c d, distinct ⟨a,b,c,d⟩ ↔ (⟨a,b,c,d⟩ : Order) ∈ permutations := by decide

structure Edges where
  left : Nat
  right : Nat
  deriving DecidableEq

structure Building where
  fixtures : Edges
  fragments : Fin 4 → Edges

def interfaceFits (s : Building) (o : Order) : Prop :=
  s.fixtures.left = (s.fragments o.a).left ∧
  (s.fragments o.a).right = (s.fragments o.b).left ∧
  (s.fragments o.b).right = (s.fragments o.c).left ∧
  (s.fragments o.c).right = (s.fragments o.d).left ∧
  (s.fragments o.d).right = s.fixtures.right

instance (s : Building) (o : Order) : Decidable (interfaceFits s o) := by
  unfold interfaceFits
  infer_instance

def fits (s : Building) (o : Order) : Prop :=
  o ∈ permutations ∧ interfaceFits s o

instance (s : Building) (o : Order) : Decidable (fits s o) := by
  unfold fits
  infer_instance

def fitting (s : Building) : List Order :=
  permutations.filter fun o => decide (interfaceFits s o)

structure Span (α : Type) where
  lo : α
  hi : α
  deriving DecidableEq

structure Strip (α : Type) where
  left : Span α
  right : Span α
  deriving DecidableEq

structure Tracks (α : Type) where
  pieces : Fin 4 → Fin 4 → Strip α
  terminals : Fin 4 → Strip α

structure Seating where
  lipWidth : Int
  recessWidth : Int
  lipDepth : Int
  recessDepth : Int
  backingThickness : Int
  glazedThickness : Int
  adjacentStations : Int

structure World where
  den : Int
  assembly : Building
  paint : Tracks Int
  dimensions : Seating

structure Evidence where
  assembly : Building
  paint : Tracks Interval

def inBand (e : Interval) (d x : Int) : Prop :=
  e.lo*d ≤ x ∧ x ≤ e.hi*d

instance (e : Interval) (d x : Int) : Decidable (inBand e d x) := by
  unfold inBand
  infer_instance

def Span.holds (e : Span Interval) (d : Int) (s : Span Int) : Prop :=
  inBand e.lo d s.lo ∧ inBand e.hi d s.hi

instance (e : Span Interval) (d : Int) (s : Span Int) : Decidable (e.holds d s) := by
  unfold Span.holds
  infer_instance

def Strip.holds (e : Strip Interval) (d : Int) (s : Strip Int) : Prop :=
  e.left.holds d s.left ∧ e.right.holds d s.right

instance (e : Strip Interval) (d : Int) (s : Strip Int) : Decidable (e.holds d s) := by
  unfold Strip.holds
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧
  w.assembly.fixtures = e.assembly.fixtures ∧
  (∀ j, w.assembly.fragments j = e.assembly.fragments j) ∧
  (∀ j r, (e.paint.pieces j r).holds w.den (w.paint.pieces j r)) ∧
  (∀ r, (e.paint.terminals r).holds w.den (w.paint.terminals r))

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

def lowerLimits (r : Fin 4) : Int := (#v[20000,80000,139000,199000]).get r

def upperLimits (r : Fin 4) : Int := (#v[68000,128000,187000,247000]).get r

def rowMargins (d : Int) (r : Fin 4) (s : Span Int) : Prop :=
  (lowerLimits r + 4000)*d < s.lo ∧
  s.lo < s.hi ∧
  s.hi < (upperLimits r - 4000)*d

instance (d : Int) (r : Fin 4) (s : Span Int) : Decidable (rowMargins d r s) := by
  unfold rowMargins
  infer_instance

theorem separateTrackEnvelopes :
    ∀ r s : Fin 4, r < s → upperLimits r < lowerLimits s := by decide

def validSeating (s : Seating) : Prop :=
  0 < s.lipWidth ∧ s.lipWidth < s.recessWidth ∧
  0 < s.lipDepth ∧ s.lipDepth < s.recessDepth ∧
  0 < s.backingThickness ∧ 0 < s.glazedThickness ∧
  s.lipWidth + s.recessWidth < 2*s.adjacentStations

instance (s : Seating) : Decidable (validSeating s) := by
  unfold validSeating
  infer_instance

def Physical (w : World) : Prop :=
  0 < w.den ∧ validSeating w.dimensions ∧
  (∀ p r, rowMargins w.den r (w.paint.pieces p r).left ∧
    rowMargins w.den r (w.paint.pieces p r).right) ∧
  (∀ r, rowMargins w.den r (w.paint.terminals r).left ∧
    rowMargins w.den r (w.paint.terminals r).right)

instance (w : World) : Decidable (Physical w) := by
  unfold Physical
  infer_instance

def seam {α : Type} (t : Tracks α) (o : Order) (r : Fin 4) (i : Fin 5) :
    Span α × Span α :=
  if i = 0 then ((t.terminals r).left, (t.pieces o.a r).left)
  else if i = 1 then ((t.pieces o.a r).right, (t.pieces o.b r).left)
  else if i = 2 then ((t.pieces o.b r).right, (t.pieces o.c r).left)
  else if i = 3 then ((t.pieces o.c r).right, (t.pieces o.d r).left)
  else ((t.pieces o.d r).right, (t.terminals r).right)

def hit (p : Span Int × Span Int) : Prop :=
  p.1.lo ≤ p.2.hi ∧ p.2.lo ≤ p.1.hi

instance (p : Span Int × Span Int) : Decidable (hit p) := by
  unfold hit
  infer_instance

def Connected (w : World) (r : Fin 4) : Prop :=
  ∃ o, fits w.assembly o ∧ ∀ i, hit (seam w.paint o r i)

def hitGuard (p : Span Interval × Span Interval) : Prop :=
  p.1.lo.hi < p.2.hi.lo ∧ p.2.lo.hi < p.1.hi.lo

instance (p : Span Interval × Span Interval) : Decidable (hitGuard p) := by
  unfold hitGuard
  infer_instance

def missGuard (p : Span Interval × Span Interval) : Prop :=
  p.1.hi.hi < p.2.lo.lo ∨ p.2.hi.hi < p.1.lo.lo

instance (p : Span Interval × Span Interval) : Decidable (missGuard p) := by
  unfold missGuard
  infer_instance

def heldRoles (skip : Nat) (a b : Evidence) : Prop :=
  (skip ≠ 1 → a.assembly.fixtures = b.assembly.fixtures) ∧
  (skip ≠ 2 → a.assembly.fragments 0 = b.assembly.fragments 0 ∧
    a.assembly.fragments 1 = b.assembly.fragments 1) ∧
  (skip ≠ 3 → a.assembly.fragments 2 = b.assembly.fragments 2 ∧
    a.assembly.fragments 3 = b.assembly.fragments 3) ∧
  (skip ≠ 4 → ∀ p r, a.paint.pieces p r = b.paint.pieces p r) ∧
  (skip ≠ 5 → ∀ r, a.paint.terminals r = b.paint.terminals r)

instance (skip : Nat) (a b : Evidence) : Decidable (heldRoles skip a b) := by
  unfold heldRoles
  infer_instance

end CeramicRefit
