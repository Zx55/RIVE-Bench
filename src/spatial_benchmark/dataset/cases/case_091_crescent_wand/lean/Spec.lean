import SpatialProofs

namespace CrescentWand

structure Post where
  x : Int
  y : Int
  capTop : Int

structure World where
  radius : Int
  bottom : Int
  short : Bool
  a : Post
  b : Post
  c : Post
  d : Post

inductive Option where
  | a | b | c | d

def post (w : World) : Option → Post
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

def square (x : Int) : Int := x * x
def lowerRadius (w : World) : Int := square (w.radius - 34)
def upperRadius (w : World) : Int := square (w.radius + 34)
def squaredDistance (p : Post) : Int := square p.x + square p.y

def guardedSector (w : World) (p : Post) : Prop :=
  0 ≤ p.x ∧ 0 ≤ p.y ∧ (w.short = false ∨ p.y < p.x)

-- Away from the end stops, the distance to the allowed orbit is its radial
-- separation. The source and renderer check the relevant angular clearance.
def outcome (w : World) (option : Option) : Prop :=
  let p := post w option
  guardedSector w p ∧ lowerRadius w ≤ squaredDistance p ∧
    squaredDistance p ≤ upperRadius w ∧ 0 ≤ p.capTop - w.bottom

instance (w : World) (p : Post) : Decidable (guardedSector w p) := by
  unfold guardedSector
  infer_instance

instance (w : World) (k : Option) : Decidable (outcome w k) := by
  unfold outcome
  infer_instance

structure Range where
  lo : Int
  hi : Int

def InBand (x : Int) (r : Range) : Prop := r.lo ≤ x ∧ x ≤ r.hi

instance (x : Int) (r : Range) : Decidable (InBand x r) := by unfold InBand; infer_instance

structure TestEvidence where
  x : Range
  y : Range
  d2 : Range
  heightGap : Range

structure Evidence where
  lower : Range
  upper : Range
  a : TestEvidence
  b : TestEvidence
  c : TestEvidence
  d : TestEvidence

def AtMeasured (w : World) (p : Post) (e : TestEvidence) : Prop :=
  InBand p.x e.x ∧ InBand p.y e.y ∧
  InBand (squaredDistance p) e.d2 ∧ InBand (p.capTop - w.bottom) e.heightGap

instance (w : World) (p : Post) (e : TestEvidence) : Decidable (AtMeasured w p e) := by
  unfold AtMeasured
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  InBand (lowerRadius w) e.lower ∧ InBand (upperRadius w) e.upper ∧ w.short = false ∧
  AtMeasured w w.a e.a ∧ AtMeasured w w.b e.b ∧ AtMeasured w w.c e.c ∧ AtMeasured w w.d e.d

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

end CrescentWand
