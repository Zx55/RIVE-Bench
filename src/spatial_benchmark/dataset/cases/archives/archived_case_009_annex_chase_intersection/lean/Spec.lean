import SpatialProofs
import Lean

namespace Annex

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

structure V where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq

structure Box where
  x : Band
  y : Band
  z : Band

def V.sub (a b : V) : V := ⟨a.x-b.x, a.y-b.y, a.z-b.z⟩
def V.dot (a b : V) : Int := a.x*b.x + a.y*b.y + a.z*b.z
def V.sq (a : V) : Int := a.dot a
def V.mul (s : Int) (a : V) : V := ⟨s*a.x,s*a.y,s*a.z⟩
def V.mix (n i : Int) (a b : V) : V :=
  ⟨(n-i)*a.x+i*b.x,(n-i)*a.y+i*b.y,(n-i)*a.z+i*b.z⟩

def Band.scale (i : Int) (b : Band) : Band := (Band.mk i i).mul b
def Box.contains (b : Box) (s : Int) (a : V) : Prop :=
  b.x.contains s a.x ∧ b.y.contains s a.y ∧ b.z.contains s a.z
instance (b : Box) (s : Int) (a : V) : Decidable (b.contains s a) := by
  unfold Box.contains
  infer_instance

def Box.sub (a b : Box) : Box := ⟨a.x.sub b.x,a.y.sub b.y,a.z.sub b.z⟩
def Box.dot (a b : Box) : Band :=
  ((a.x.mul b.x).add (a.y.mul b.y)).add (a.z.mul b.z)
def Box.mix (n i : Int) (a b : Box) : Box :=
  ⟨(a.x.scale (n-i)).add (b.x.scale i),
   (a.y.scale (n-i)).add (b.y.scale i),
   (a.z.scale (n-i)).add (b.z.scale i)⟩
def Box.point (a : V) : Box := ⟨⟨a.x,a.x⟩,⟨a.y,a.y⟩,⟨a.z,a.z⟩⟩

structure Line where
  a : V
  b : V
  deriving DecidableEq

structure Trial where
  a : Box
  b : Box

structure Site where
  scale : Int
  west : Bool → V
  east : Bool → V
  head : V
  inner : Int
  chooseWest : Bool
  chooseEast : Bool
  trials : Fin 4 → Line

structure Source where
  west : Bool → Box
  east : Bool → Box
  head : Box
  inner : Band
  trials : Fin 4 → Trial

def Site.from (s : Site) := s.west s.chooseWest
def Site.to (s : Site) := s.east s.chooseEast

-- X 2.8 lies at 7/20 of the photographed 0-to-8 station interval.
def Registered (s : Site) : Prop :=
  V.mix 20 7 s.from s.to=V.mul 20 s.head

instance (s : Site) : Decidable (Registered s) := by
  unfold Registered
  infer_instance

def Site.fits (s : Site) (b : Source) : Prop :=
  (0<s.scale) ∧ b.inner.contains s.scale s.inner ∧ b.head.contains s.scale s.head ∧
  (∀ j, (b.west j).contains s.scale (s.west j) ∧
        (b.east j).contains s.scale (s.east j)) ∧
  ∀ j, (b.trials j).a.contains s.scale (s.trials j).a ∧
       (b.trials j).b.contains s.scale (s.trials j).b

instance (s : Site) (b : Source) : Decidable (s.fits b) := by
  unfold Site.fits
  infer_instance

def Source.residual (s : Source) (i j : Bool) :=
  (Box.mix 20 7 (s.west i) (s.east j)).sub (Box.mix 20 0 s.head s.head)

def weightedDot (n i : Int) (a b t direction : V) : Int :=
  (n-i)*((a.sub t).dot direction)+i*((b.sub t).dot direction)

def Inside (a b u v : V) (r : Int) : Prop :=
  ∃ n i j : Int, 0<n ∧ 0<i ∧ i<n ∧ 0≤j ∧ j≤n ∧
    0<weightedDot n i a b u (v.sub u) ∧
    weightedDot n i a b v (v.sub u)<0 ∧
    (V.sub (V.mix n i a b) (V.mix n j u v)).sq < (n*r)*(n*r)

def Enters (s : Site) (i : Fin 4) :=
  Inside (s.trials i).a (s.trials i).b s.from s.to s.inner

def Retains (missing : Nat) (w v : Site) :=
  w.scale=v.scale ∧ w.inner=v.inner ∧
  (missing≠1 → ∀ b, w.west b=v.west b) ∧
  (missing≠2 → ∀ b, w.east b=v.east b) ∧
  (missing≠3 → w.trials 0=v.trials 0 ∧ w.trials 1=v.trials 1) ∧
  (missing≠4 → w.trials 2=v.trials 2) ∧
  (missing≠5 → w.trials 3=v.trials 3) ∧
  (missing≠6 → w.head=v.head)

instance (n : Nat) (w v : Site) : Decidable (Retains n w v) := by
  unfold Retains
  infer_instance

end Annex
