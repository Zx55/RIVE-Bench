import SpatialProofs

namespace PierTape

structure Band where
  lo : Int
  hi : Int

def Band.fit (p : Band) (scale x : Int) : Prop := p.lo*scale ≤ x ∧ x ≤ p.hi*scale

instance (p : Band) (scale x : Int) : Decidable (p.fit scale x) :=
  inferInstanceAs (Decidable (p.lo*scale ≤ x ∧ x ≤ p.hi*scale))

structure XY (α : Type) where
  x : α
  z : α

structure Tile (α : Type) where
  lx : α
  hx : α
  lz : α
  hz : α

-- Slot order is width, depth, height, blue x, blue z, red x, red z.
structure World where
  scale : Int
  geom : Fin 7 → Int
  tiles : Fin 4 → Tile Int

structure Evidence where
  geom : Fin 7 → Band
  tiles : Fin 4 → Tile Band

-- The nine simple schedules through the five exposed cuboid faces.
-- Coefficients are the endpoint deltas after exact rigid unfolding.
-- F,L,B | F,L,T,B | F,L,T,R,B | F,R,B | F,R,T,B | F,R,T,L,B |
-- F,T,B | F,T,L,B | F,T,R,B.
def horizontal (r : Fin 9) : List (Fin 7 × Int) :=
  match r.val with
  | 0 => [(1,-1),(3,-1),(5,-1)]
  | 1 => [(1,-1),(2,-1),(3,-1),(6,1)]
  | 2 => [(0,-1),(1,-1),(3,-1),(5,1)]
  | 3 => [(0,2),(1,1),(3,-1),(5,-1)]
  | 4 => [(0,1),(1,1),(2,1),(3,-1),(6,-1)]
  | 5 => [(0,1),(1,1),(3,-1),(5,1)]
  | 6 => [(3,-1),(5,1)]
  | 7 => [(2,-1),(3,-1),(6,1)]
  | _ => [(0,1),(2,1),(3,-1),(6,-1)]

def vertical (r : Fin 9) : List (Fin 7 × Int) :=
  match r.val with
  | 0 => [(4,-1),(6,1)]
  | 1 => [(2,1),(4,-1),(5,1)]
  | 2 => [(0,1),(2,2),(4,-1),(6,-1)]
  | 3 => [(4,-1),(6,1)]
  | 4 => [(0,1),(2,1),(4,-1),(5,-1)]
  | 5 => [(0,1),(2,2),(4,-1),(6,-1)]
  | 6 => [(1,1),(2,2),(4,-1),(6,-1)]
  | 7 => [(1,1),(2,1),(4,-1),(5,1)]
  | _ => [(0,1),(1,1),(2,1),(4,-1),(5,-1)]

def evaluate (input : Fin 7 → Int) (terms : List (Fin 7 × Int)) : Int :=
  match terms with
  | [] => 0
  | (j,c) :: t => input j * c + evaluate input t

def delta (w : World) (r : Fin 9) : XY Int :=
  ⟨evaluate w.geom (horizontal r), evaluate w.geom (vertical r)⟩

def lengthSq (w : World) (r : Fin 9) : Int := (delta w r).x*(delta w r).x + (delta w r).z*(delta w r).z

def Physical (w : World) : Prop :=
  0 < w.scale ∧ 0 < w.geom 0 ∧ 0 < w.geom 1 ∧ 0 < w.geom 2 ∧
  0 < w.geom 3 ∧ w.geom 3 < w.geom 0 ∧ 0 < w.geom 4 ∧ w.geom 4 < w.geom 2 ∧
  0 < w.geom 5 ∧ w.geom 5 < w.geom 0 ∧ 0 < w.geom 6 ∧ w.geom 6 < w.geom 2

instance (w : World) : Decidable (Physical w) := by unfold Physical; infer_instance

def Tile.fit (e : Tile Band) (scale : Int) (t : Tile Int) : Prop :=
  e.lx.fit scale t.lx ∧ e.hx.fit scale t.hx ∧ e.lz.fit scale t.lz ∧ e.hz.fit scale t.hz

instance (e : Tile Band) (s : Int) (t : Tile Int) : Decidable (e.fit s t) := by
  unfold Tile.fit
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  Physical w ∧ (∀ j, (e.geom j).fit w.scale (w.geom j)) ∧ ∀ i, (e.tiles i).fit w.scale (w.tiles i)

-- These three simple strips are realized by an unobstructed chord under the
-- endpoint-interiority premises. Other schedules contribute certified lower bounds.
def Realized (w : World) (r : Fin 9) : Prop :=
  Physical w ∧ (r = 0 ∨ r = 3 ∨ r = 6)

def Dominates (w : World) (r : Fin 9) : Prop := ∀ j, j ≠ r → lengthSq w r < lengthSq w j

def pointAt (w : World) (r : Fin 9) (num den : Int) : XY Int :=
  ⟨w.geom 3*den + (delta w r).x*num, w.geom 4*den + (delta w r).z*num⟩

def Contained (t : Tile Int) (p : XY Int) (den : Int) : Prop :=
  t.lx*den < p.x ∧ p.x < t.hx*den ∧ t.lz*den < p.z ∧ p.z < t.hz*den

def Crosses (w : World) (r : Fin 9) (i : Fin 4) : Prop :=
  ∃ num den : Int, 0 < den ∧ 0 ≤ num ∧ num ≤ den ∧ Contained (w.tiles i) (pointAt w r num den) den

def answer (w : World) (i : Fin 4) : Prop :=
  ∃ r, Realized w r ∧ Dominates w r ∧ Crosses w r i

end PierTape
