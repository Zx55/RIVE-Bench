import SpatialProofs

namespace Courtyard

inductive Pick where
  | a | b | c | d
  deriving DecidableEq

structure XY where
  u : Int
  v : Int
  deriving DecidableEq

def det (p q r : XY) : Int :=
  (q.u - p.u) * (r.v - p.v) - (q.v - p.v) * (r.u - p.u)

def fromBelow (p : XY) : XY := ⟨p.u, -p.v⟩
def yawHalf (p : XY) : XY := ⟨-p.u, -p.v⟩

structure Q where
  n : Int
  d : Int
  pos : 0 < d

def integer (n : Int) : Q := ⟨n, 1, by decide⟩

structure Band where
  lo : Int
  hi : Int

abbrev Band.covers (b : Band) (q : Q) : Prop := b.lo * q.d ≤ q.n ∧ q.n ≤ b.hi * q.d

structure Box where
  x : Band
  y : Band

abbrev Box.covers (b : Box) (x y : Q) : Prop := b.x.covers x ∧ b.y.covers y

structure Trace where
  m : Int
  b : Int
  span : Int
  pos : 0 < span

def Trace.atX (line : Trace) (x : Q) : Q :=
  ⟨line.m * x.n + line.b * x.d, line.span * x.d, Int.mul_pos line.pos x.pos⟩

-- An arbitrary old opaque cross-section and each affine horizontal sightline.
structure Scene where
  occupied : Q → Q → Prop
  line : Pick → Trace

abbrev Blocks (w : Scene) (p : Pick) : Prop :=
  ∃ x : Q, w.occupied x ((w.line p).atX x)

structure Evidence where
  outer : Box
  inner : Box
  sample : Int
  whole : Pick → Band
  witness : Pick → Band

-- The complete range over the outer slab is derived by endpoint interpolation.
-- The independent inside plane gives a sufficient obstruction witness.
structure Admissible (e : Evidence) (w : Scene) : Prop where
  outer : ∀ x y, w.occupied x y → e.outer.covers x y
  inner : ∀ x y, e.inner.covers x y → w.occupied x y
  bounded : ∀ p x, e.outer.x.covers x → (e.whole p).covers ((w.line p).atX x)
  sampled : ∀ p, (e.witness p).covers ((w.line p).atX (integer e.sample))

abbrev Fits (e : Evidence) (p : Pick) : Prop :=
  e.inner.x.lo ≤ e.sample ∧ e.sample ≤ e.inner.x.hi ∧
    e.inner.y.lo ≤ (e.witness p).lo ∧ (e.witness p).hi ≤ e.inner.y.hi

abbrev Avoids (e : Evidence) (p : Pick) : Prop :=
  (e.whole p).hi < e.outer.y.lo ∨ e.outer.y.hi < (e.whole p).lo

end Courtyard
