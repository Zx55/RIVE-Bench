import SpatialProofs
import Std

namespace PottingStand

structure Point where
  x : Int
  y : Int

def unorderedEdge (i j : Fin 3) : Nat × Nat :=
  (min i.val j.val, max i.val j.val)

def edgesFrom (map : Fin 3 → Fin 3) (ranked : List (Fin 3 × Fin 3)) : List (Nat × Nat) :=
  ranked.map (fun (x, y) => unorderedEdge (map x) (map y))

def mapping (a b c : Fin 3) (i : Fin 3) : Fin 3 :=
  if i.val = 0 then a else if i.val = 1 then b else c

structure Band where
  lo : Int
  hi : Int

structure Box where
  x : Band
  y : Band

structure World where
  rxx : Int
  rxy : Int
  ryx : Int
  ryy : Int
  tx : Int
  ty : Int
  denominator : Int
  clasp : Point

def worldPoint (w : World) : Point :=
  ⟨w.rxx * w.clasp.x + w.rxy * w.clasp.y + w.denominator * w.tx,
   w.ryx * w.clasp.x + w.ryy * w.clasp.y + w.denominator * w.ty⟩

def sq (x : Int) : Int := x * x

def distanceSq (p q : Point) : Int := sq (p.x - q.x) + sq (p.y - q.y)

def holds (band : Band) (x : Int) : Prop := band.lo ≤ x ∧ x ≤ band.hi

def observed (box : Box) (p : Point) : Prop := holds box.x p.x ∧ holds box.y p.y

instance (b : Box) (p : Point) : Decidable (observed b p) :=
  inferInstanceAs (Decidable ((b.x.lo ≤ p.x ∧ p.x ≤ b.x.hi) ∧
    (b.y.lo ≤ p.y ∧ p.y ≤ b.y.hi)))

def closest (d : Fin 4 → Int) (i : Fin 4) : Prop :=
  ∀ j : Fin 4, i ≠ j → d i < d j

instance (d : Fin 4 → Int) (i : Fin 4) : Decidable (closest d i) :=
  inferInstanceAs (Decidable (∀ j : Fin 4, i ≠ j → d i < d j))

def axisLower (a b : Band) : Int :=
  max 0 (max (b.lo - a.hi) (a.lo - b.hi))

def axisUpper (a b : Band) : Int :=
  max (a.hi - b.lo) (b.hi - a.lo)

def distanceLower (a b : Box) : Int := sq (axisLower a.x b.x) + sq (axisLower a.y b.y)

def distanceUpper (a b : Box) : Int := sq (axisUpper a.x b.x) + sq (axisUpper a.y b.y)

def atScale (s : Int) (b : Box) : Box :=
  ⟨⟨s * b.x.lo, s * b.x.hi⟩, ⟨s * b.y.lo, s * b.y.hi⟩⟩

end PottingStand
