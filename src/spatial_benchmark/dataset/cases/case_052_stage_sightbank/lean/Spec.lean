import SpatialProofs
import Lean

namespace Sightbank

structure Band where
  lo : Int
  hi : Int
  deriving Repr

def Band.contains (b : Band) (u x : Int) : Prop :=
  b.lo * u ≤ x ∧ x ≤ b.hi * u

instance (b : Band) (u x : Int) : Decidable (b.contains u x) := by
  unfold Band.contains
  infer_instance

def Band.add (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩
def Band.sub (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def Band.mul (a b : Band) : Band :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

structure Point where
  x : Int
  y : Int
  z : Int
  deriving Repr, DecidableEq

structure StripePair where
  c0 : Int
  z0 : Int
  c1 : Int
  z1 : Int
  deriving Repr, DecidableEq

structure StripeBand where
  c0 : Band
  z0 : Band
  c1 : Band
  z1 : Band
  deriving Repr

def planeAt (p : StripePair) (z test : Int) : Int :=
  (p.c1 - test) * (z - p.z0) + (p.c0 - test) * (p.z1 - z)

def StripePair.aligned (s : StripePair) (c z : Int) : Prop :=
  planeAt s z c = 0

def StripeBand.contains (b : StripeBand) (u : Int) (r : StripePair) : Prop :=
  b.c0.contains u r.c0 ∧ b.z0.contains u r.z0 ∧
  b.c1.contains u r.c1 ∧ b.z1.contains u r.z1

def planeBand (p : StripeBand) (z test : Band) : Band :=
  ((p.c1.sub test).mul (z.sub p.z0)).add
    ((p.c0.sub test).mul (p.z1.sub z))

structure RodPair where
  nearL : Int
  nearR : Int
  nearY : Int
  nearZ : Int
  farX0 : Int
  farX1 : Int
  farY : Int
  farZ0 : Int
  farZ1 : Int
  deriving Repr, DecidableEq

structure RodBand where
  nearL : Band
  nearR : Band
  nearY : Band
  nearZ : Band
  farX0 : Band
  farX1 : Band
  farY : Band
  farZ0 : Band
  farZ1 : Band
  deriving Repr

def RodBand.contains (b : RodBand) (u : Int) (r : RodPair) : Prop :=
  b.nearL.contains u r.nearL ∧ b.nearR.contains u r.nearR ∧
  b.nearY.contains u r.nearY ∧ b.nearZ.contains u r.nearZ ∧
  b.farX0.contains u r.farX0 ∧ b.farX1.contains u r.farX1 ∧
  b.farY.contains u r.farY ∧ b.farZ0.contains u r.farZ0 ∧
  b.farZ1.contains u r.farZ1

def RodPair.ordered (r : RodPair) (e : Point) : Prop :=
  e.y < r.nearY ∧ r.nearY < r.farY ∧ r.nearL < r.nearR ∧ r.farZ0 < r.farZ1

-- Height in the far row minus edge, multiplied by its positive near-depth denominator.
def heightEdge (r : RodPair) (e : Point) (edge : Int) : Int :=
  (r.nearZ - edge) * (r.nearY - e.y) +
  (r.nearZ - e.z) * (r.farY - r.nearY)

-- Lateral projected intersection minus edge, multiplied by positive depth and far rise.
def lateralEdge (r : RodPair) (e : Point) (edge : Int) : Int :=
  ((e.x - edge) * (r.farY - r.nearY) +
   (r.farX0 - edge) * (r.nearY - e.y)) * (r.farZ1 - r.farZ0) +
  (r.farX1 - r.farX0) * heightEdge r e r.farZ0

def RodPair.crosses (r : RodPair) (e : Point) : Prop :=
  r.ordered e ∧
  0 < heightEdge r e r.farZ0 ∧ heightEdge r e r.farZ1 < 0 ∧
  0 < lateralEdge r e r.nearL ∧ lateralEdge r e r.nearR < 0

-- Positive numerators for the two segment parameters and positive spare length to each end.
def InteriorWitness (r : RodPair) (e : Point) : Prop :=
  ∃ a b c d : Int, 0 < a ∧ 0 < b ∧ 0 < c ∧ 0 < d ∧
    a = heightEdge r e r.farZ0 ∧ b = -heightEdge r e r.farZ1 ∧
    c = lateralEdge r e r.nearL ∧ d = -lateralEdge r e r.nearR ∧
    a < a + b ∧ c < c + d

-- The selected interior points lie on one ray with both depths forward.
def SameRay (r : RodPair) (e : Point) (n nd f fd : Int) : Prop :=
  0 < n ∧ n < nd ∧ 0 < f ∧ f < fd ∧ e.y < r.nearY ∧ r.nearY < r.farY ∧
  (((r.nearL - e.x) * nd + (r.nearR - r.nearL) * n) * (r.farY - e.y)) * fd =
    (((r.farX0 - e.x) * fd + (r.farX1 - r.farX0) * f) * (r.nearY - e.y)) * nd ∧
  (r.nearZ - e.z) * (r.farY - e.y) * fd =
    ((r.farZ0 - e.z) * fd + (r.farZ1 - r.farZ0) * f) * (r.nearY - e.y)

instance (r : RodPair) (e : Point) (n nd f fd : Int) : Decidable (SameRay r e n nd f fd) := by
  unfold SameRay
  infer_instance

structure EyeBand where
  x : Band
  y : Band
  z : Band
  deriving Repr

def EyeBand.contains (b : EyeBand) (u : Int) (p : Point) : Prop :=
  b.x.contains u p.x ∧ b.y.contains u p.y ∧ b.z.contains u p.z

def heightBand (r : RodBand) (e : EyeBand) (edge : Band) : Band :=
  ((r.nearZ.sub edge).mul (r.nearY.sub e.y)).add
  ((r.nearZ.sub e.z).mul (r.farY.sub r.nearY))

def lateralBand (r : RodBand) (e : EyeBand) (edge : Band) : Band :=
  ((((e.x.sub edge).mul (r.farY.sub r.nearY)).add
    ((r.farX0.sub edge).mul (r.nearY.sub e.y))).mul (r.farZ1.sub r.farZ0)).add
  ((r.farX1.sub r.farX0).mul (heightBand r e r.farZ0))

structure World where
  scale : Int
  red : StripePair
  blue : StripePair
  eye : Point
  pairs : Fin 4 → RodPair

structure Source where
  red : StripeBand
  blue : StripeBand
  height : Band
  pairs : Fin 4 → RodBand

def World.payload (w : World) : Prop :=
  0 < w.scale ∧
  w.red.z0 < w.red.z1 ∧ w.blue.z0 < w.blue.z1 ∧
  w.red.aligned w.eye.y w.eye.z ∧ w.blue.aligned w.eye.x w.eye.z

def World.fits (w : World) (b : Source) : Prop :=
  w.payload ∧
  b.red.contains w.scale w.red ∧ b.blue.contains w.scale w.blue ∧
  b.height.contains w.scale w.eye.z ∧
  ∀ i, (b.pairs i).contains w.scale (w.pairs i)

def World.accessible (w : World) : Prop :=
  -1500 * w.scale < w.eye.x ∧ w.eye.x < 1450 * w.scale ∧
  -900 * w.scale < w.eye.y ∧ w.eye.y < 1600 * w.scale ∧ 0 < w.eye.z

def Retains (excluded : Nat) (w v : World) : Prop :=
  w.scale = v.scale ∧
  (excluded ≠ 1 → w.red = v.red) ∧ (excluded ≠ 2 → w.blue = v.blue) ∧
  (excluded ≠ 3 → w.eye.z = v.eye.z) ∧
  (excluded ≠ 4 → w.pairs 0 = v.pairs 0 ∧ w.pairs 1 = v.pairs 1) ∧
  (excluded ≠ 5 → w.pairs 2 = v.pairs 2 ∧ w.pairs 3 = v.pairs 3)

instance (r : RodPair) (e : Point) : Decidable (r.crosses e) := by
  unfold RodPair.crosses RodPair.ordered
  infer_instance

instance (w : World) : Decidable w.payload := by
  unfold World.payload StripePair.aligned
  infer_instance

instance (w : World) : Decidable w.accessible := by
  unfold World.accessible
  infer_instance

instance (b : StripeBand) (s : Int) (r : StripePair) : Decidable (b.contains s r) := by
  unfold StripeBand.contains
  infer_instance

instance (b : RodBand) (s : Int) (r : RodPair) : Decidable (b.contains s r) := by
  unfold RodBand.contains
  infer_instance

instance (w : World) (b : Source) : Decidable (w.fits b) := by
  unfold World.fits
  infer_instance

instance (i : Nat) (a b : World) : Decidable (Retains i a b) := by
  unfold Retains
  infer_instance

end Sightbank
