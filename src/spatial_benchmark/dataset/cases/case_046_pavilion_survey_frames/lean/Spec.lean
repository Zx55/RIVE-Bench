import SpatialProofs

namespace PavilionSurvey

structure Vec where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq

def Vec.sub (a b : Vec) : Vec := ⟨a.x - b.x, a.y - b.y, a.z - b.z⟩
def dot (a b : Vec) : Int := a.x*b.x + a.y*b.y + a.z*b.z

def det (a b c : Vec) : Int :=
  a.x*(b.y*c.z - b.z*c.y) - a.y*(b.x*c.z - b.z*c.x) + a.z*(b.x*c.y - b.y*c.x)

structure Four where
  a : Vec
  b : Vec
  c : Vec
  d : Vec

def Four.get (a : Four) (i : Fin 4) : Vec :=
  if i.val = 0 then a.a else if i.val = 1 then a.b else if i.val = 2 then a.c else a.d

def Four.volume (t : Four) : Int := det (t.b.sub t.a) (t.c.sub t.a) (t.d.sub t.a)

def distance (a b : Vec) : Int := dot (a.sub b) (a.sub b)

def distances (t : Four) : List Int :=
  [distance t.b t.a, distance t.c t.a, distance t.d t.a,
   distance t.b t.c, distance t.b t.d, distance t.c t.d]

def combination (t : Four) (u : Vec) : Vec :=
  let a := t.b.sub t.a
  let b := t.c.sub t.a
  let c := t.d.sub t.a
  ⟨u.x*a.x+u.y*b.x+u.z*c.x, u.x*a.y+u.y*b.y+u.z*c.y, u.x*a.z+u.y*b.z+u.z*c.z⟩

-- Express the unique centered basis map by mapping the same affine coefficients
-- in each tetrahedron. Nonzero determinants make both coordinate charts bijective.
-- This map preserves dot products exactly; its determinant is positive when
-- the ratio of the two coordinate determinants is positive.
def ProperRigid (a b : Four) : Prop :=
  a.volume ≠ 0 ∧ b.volume ≠ 0 ∧
  (∀ u v, dot (combination a u) (combination a v) = dot (combination b u) (combination b v)) ∧
  0 < a.volume*b.volume

structure World where
  mount : Four
  frames : Fin 4 → Four
  upperSeat : Bool
  upperEdge : Fin 4 → Bool

def answer (w : World) (i : Fin 4) : Prop := ProperRigid w.mount (w.frames i)
def chosen (w : World) (i : Fin 4) : Prop := answer w i ∧ w.upperSeat = w.upperEdge i

def directed (positive : Bool) (n : Int) : Prop := if positive then 0 < n else n < 0

instance (positive : Bool) (n : Int) : Decidable (directed positive n) := by
  unfold directed
  split <;> infer_instance

-- The color order always is coral, blue, green, ivory. The two observed directed
-- rods are coral→blue and green→ivory in coordinates right, away and up.
structure Cross where
  lowerX : Int
  lowerY : Int
  upperX : Int
  upperY : Int
  rise : Int

def Cross.volume (c : Cross) : Int := c.rise*(c.lowerY*c.upperX-c.lowerX*c.upperY)

structure Bearings where
  lx : Bool
  ly : Bool
  ux : Bool
  uy : Bool

def Bearings.fit (r : Bearings) (c : Cross) : Prop :=
  directed r.lx c.lowerX ∧ directed r.ly c.lowerY ∧ directed r.ux c.upperX ∧
    directed r.uy c.upperY ∧ 0 < c.rise

-- Normalize coordinate-unit changes introduced by the observed floor chart.
-- A used chart is right-handed and each multiplier must be strictly positive.
def PosScale (a b : Int) : Prop :=
  ∃ m n : Int, 0 < m ∧ 0 < n ∧ m*a = n*b

structure Band where
  lo : Int
  hi : Int

def Band.fit (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

structure Patch where
  x : Band
  y : Band

def Patch.fit (r : Patch) (a : Vec) : Prop := r.x.fit a.x ∧ r.y.fit a.y

instance (b : Band) (x : Int) : Decidable (b.fit x) :=
  inferInstanceAs (Decidable (b.lo ≤ x ∧ x ≤ b.hi))

instance (b : Patch) (p : Vec) : Decidable (b.fit p) :=
  inferInstanceAs (Decidable (b.x.fit p.x ∧ b.y.fit p.y))

structure PhotoTriangle where
  pivot : Patch
  next : Patch
  tail : Patch
  towardRight : Bool

structure Order where
  a : Fin 4
  b : Fin 4
  c : Fin 4
  d : Fin 4

def Order.apply (o : Order) (t : Four) : Four := ⟨t.get o.a,t.get o.b,t.get o.c,t.get o.d⟩

structure FramePhoto where
  triangle : PhotoTriangle
  order : Order

structure Evidence where
  mount : Bearings
  shots : Fin 4 → FramePhoto
  upperSeat : Bool
  upperEdge : Fin 4 → Bool

def planarArea (p q r : Vec) : Int := (q.x-p.x)*(r.y-p.y) - (q.y-p.y)*(r.x-p.x)

def FramePhoto.observe (photo : FramePhoto) (t : Four) : Prop :=
  ∃ p q r : Vec, ∃ rise : Int,
    photo.triangle.pivot.fit p ∧ photo.triangle.next.fit q ∧ photo.triangle.tail.fit r ∧
    0 < rise ∧ PosScale (photo.order.apply t).volume (planarArea p q r * rise)

def Admits (e : Evidence) (w : World) : Prop :=
  (∃ c : Cross, e.mount.fit c ∧ PosScale w.mount.volume c.volume) ∧
    ∀ i, distances w.mount = distances (w.frames i) ∧ (e.shots i).observe (w.frames i)

def FitAdmits (e : Evidence) (w : World) : Prop :=
  Admits e w ∧ w.upperSeat = e.upperSeat ∧ w.upperEdge = e.upperEdge

end PavilionSurvey
