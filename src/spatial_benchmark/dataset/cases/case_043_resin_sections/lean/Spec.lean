import SpatialProofs

namespace ResinSections

structure Band where
  lo : Int
  hi : Int
  deriving DecidableEq

structure Three (α : Type) where
  a : α
  b : α
  c : α
  deriving DecidableEq

def Band.fit (i : Band) (scale num : Int) : Prop :=
  i.lo * scale ≤ num ∧ num ≤ i.hi * scale

instance (i : Band) (scale num : Int) : Decidable (i.fit scale num) :=
  inferInstanceAs (Decidable (i.lo * scale ≤ num ∧ num ≤ i.hi * scale))

def fitThree (b : Three Band) (s : Int) (x : Three Int) : Prop :=
  b.a.fit s x.a ∧ b.b.fit s x.b ∧ b.c.fit s x.c

instance (b : Three Band) (s : Int) (x : Three Int) : Decidable (fitThree b s x) :=
  inferInstanceAs (Decidable (b.a.fit s x.a ∧ b.b.fit s x.b ∧ b.c.fit s x.c))

abbrev PointScale : Int := 1000000

-- Three normalized signed barycentric coefficients over the noncollinear
-- registered witness columns. The values represent any rational vertex.
structure Vertex where
  den : Int
  weights : Three Int

structure Panel (α : Type) where
  nearLeft : α
  nearRight : α
  farLeft : α
  farRight : α

def Panel.get (p : Panel α) (side : Bool) (endpt : Bool) : α :=
  if side then (if endpt then p.farRight else p.farLeft)
  else (if endpt then p.nearRight else p.nearLeft)

structure World where
  hden : Int
  lower : Three Int
  upper : Three Int
  cut : Int
  panels : Fin 4 → Panel Vertex

structure Evidence where
  lower : Three Band
  upper : Three Band
  cut : Band
  panels : Fin 4 → Panel (Three Band)

def fitsVertex (b : Three Band) (v : Vertex) : Prop :=
  0 < v.den ∧
    v.weights.a + v.weights.b + v.weights.c = v.den ∧
    fitThree b v.den ⟨PointScale * v.weights.a, PointScale * v.weights.b, PointScale * v.weights.c⟩

instance (b : Three Band) (v : Vertex) : Decidable (fitsVertex b v) :=
  inferInstanceAs (Decidable (0 < v.den ∧
    v.weights.a + v.weights.b + v.weights.c = v.den ∧
    fitThree b v.den ⟨PointScale * v.weights.a, PointScale * v.weights.b, PointScale * v.weights.c⟩))

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.hden ∧ fitThree e.lower w.hden w.lower ∧ fitThree e.upper w.hden w.upper ∧
    e.cut.fit w.hden w.cut ∧
    ∀ i s t, fitsVertex ((e.panels i).get s t) ((w.panels i).get s t)

def MatchesOmission (e : Evidence) (w : World) (omittedRole : Nat) : Prop :=
  0 < w.hden ∧
  (omittedRole = 1 ∨ (e.lower.a.fit w.hden w.lower.a ∧ e.upper.a.fit w.hden w.upper.a)) ∧
  (omittedRole = 2 ∨ (e.lower.b.fit w.hden w.lower.b ∧ e.upper.b.fit w.hden w.upper.b)) ∧
  (omittedRole = 3 ∨ (e.lower.c.fit w.hden w.lower.c ∧ e.upper.c.fit w.hden w.upper.c)) ∧
  (omittedRole = 4 ∨ e.cut.fit w.hden w.cut) ∧
  (omittedRole = 5 ∨ ∀ i s t, fitsVertex ((e.panels i).get s t) ((w.panels i).get s t))

def weighted (h weight : Three Int) : Int :=
  h.a * weight.a + h.b * weight.b + h.c * weight.c

def diffs (h : Three Int) (z : Int) : Three Int :=
  ⟨h.a - z, h.b - z, h.c - z⟩

def lowerGap (w : World) (v : Vertex) : Int := weighted (diffs ⟨w.cut, w.cut, w.cut⟩ 0) v.weights - weighted w.lower v.weights

def upperGap (w : World) (v : Vertex) : Int := weighted (diffs w.upper w.cut) v.weights

-- Multiplying all values at either endpoint by its positive denominator
-- preserves existence of nonnegative interpolation weights on the edge.
def EdgeHasBlue (w : World) (p q : Vertex) : Prop :=
  ∃ a b : Int, 0 ≤ a ∧ 0 ≤ b ∧ 0 < a + b ∧
    0 ≤ a * lowerGap w p + b * lowerGap w q ∧
    0 ≤ a * upperGap w p + b * upperGap w q

def physicalAt (w : World) (v : Vertex) : Prop :=
  0 < v.den ∧ v.weights.a + v.weights.b + v.weights.c = v.den ∧
    0 < weighted w.lower v.weights ∧
    weighted w.lower v.weights < weighted w.upper v.weights ∧
    weighted w.upper v.weights < 16000 * w.hden * v.den

instance (w : World) (v : Vertex) : Decidable (physicalAt w v) :=
  inferInstanceAs (Decidable (0 < v.den ∧ v.weights.a + v.weights.b + v.weights.c = v.den ∧
    0 < weighted w.lower v.weights ∧ weighted w.lower v.weights < weighted w.upper v.weights ∧
    weighted w.upper v.weights < 16000 * w.hden * v.den))

def answer (w : World) (i : Fin 4) : Prop :=
  EdgeHasBlue w (w.panels i).nearLeft (w.panels i).nearRight ∧
    EdgeHasBlue w (w.panels i).farLeft (w.panels i).farRight

end ResinSections
