import SpatialProofs

namespace SlingCrate

structure Pt where
  x : Int
  z : Int

structure World where
  hook : Pt
  balance : Pt
  railDrop : Int
  a : Pt
  b : Pt
  c : Pt
  d : Pt

inductive Option where
  | a | b | c | d

def peg (w : World) : Option → Pt
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

def subtract (p q : Pt) : Pt := ⟨p.x-q.x, p.z-q.z⟩
def scalar (p q : Pt) : Int := p.x*q.x+p.z*q.z
def verticalNumerator (w : World) (p : Pt) : Int :=
  scalar (subtract w.hook w.balance) (subtract p w.hook)
def normSq (w : World) : Int :=
  let direction := subtract w.hook w.balance
  scalar direction direction

def squaredReserve (w : World) (p : Pt) : Int :=
  let d := verticalNumerator w p
  w.railDrop * w.railDrop * normSq w - d * d

-- A nonnegative tip height is clear. For a lower tip, square only
-- after determining the sign of the signed height above the hook.
def outcome (w : World) (o : Option) : Prop :=
  0 ≤ verticalNumerator w (peg w o) ∨ 0 < squaredReserve w (peg w o)

instance (w : World) (o : Option) : Decidable (outcome w o) := by
  unfold outcome
  infer_instance

structure Range where
  lo : Int
  hi : Int

def InBand (x : Int) (band : Range) : Prop := band.lo ≤ x ∧ x ≤ band.hi

instance (x : Int) (r : Range) : Decidable (InBand x r) := by unfold InBand; infer_instance

structure ProjectionBand where
  signedDot : Range
  reserve : Range

structure Evidence where
  a : ProjectionBand
  b : ProjectionBand
  c : ProjectionBand
  d : ProjectionBand

def Compatible (w : World) (p : Pt) (b : ProjectionBand) : Prop :=
  InBand (verticalNumerator w p) b.signedDot ∧ InBand (squaredReserve w p) b.reserve

instance (w : World) (p : Pt) (b : ProjectionBand) : Decidable (Compatible w p b) := by
  unfold Compatible
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  Compatible w w.a e.a ∧ Compatible w w.b e.b ∧ Compatible w w.c e.c ∧ Compatible w w.d e.d

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by unfold Admits; infer_instance

end SlingCrate
