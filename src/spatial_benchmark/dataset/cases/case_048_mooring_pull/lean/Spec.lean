import SpatialProofs
import Lean

namespace Mooring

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

structure Vector where
  x : Int
  y : Int

def det (u v : Vector) : Int := u.x * v.y - u.y * v.x

def Vector.scale (c : Int) (v : Vector) : Vector := ⟨c * v.x, c * v.y⟩
def Vector.add (u v : Vector) : Vector := ⟨u.x + v.x, u.y + v.y⟩

structure VectorBand where
  x : Band
  y : Band

def VectorBand.contains (b : VectorBand) (u : Int) (v : Vector) : Prop :=
  b.x.contains u v.x ∧ b.y.contains u v.y

instance (b : VectorBand) (u : Int) (v : Vector) : Decidable (b.contains u v) := by
  unfold VectorBand.contains
  infer_instance

def VectorBand.scale (c : Int) (b : VectorBand) : VectorBand :=
  ⟨(Band.mk c c).mul b.x, (Band.mk c c).mul b.y⟩

def VectorBand.add (a b : VectorBand) : VectorBand := ⟨a.x.add b.x, a.y.add b.y⟩

def detBand (u v : VectorBand) : Band :=
  (u.x.mul v.y).sub (u.y.mul v.x)

structure Pair where
  leftRay : Vector
  rightRay : Vector

structure PairBand where
  leftRay : VectorBand
  rightRay : VectorBand

structure World where
  scale : Int
  red : Vector
  teal : Vector
  redBlocks : Int
  tealBlocks : Int
  cleats : Fin 4 → Pair

structure Source where
  red : VectorBand
  teal : VectorBand
  redBlocks : Int
  tealBlocks : Int
  cleats : Fin 4 → PairBand

def World.result (w : World) : Vector :=
  (w.red.scale w.redBlocks).add (w.teal.scale w.tealBlocks)

def World.hidden (w : World) : Vector := w.result.scale (-1)

def Source.result (b : Source) : VectorBand :=
  (b.red.scale b.redBlocks).add (b.teal.scale b.tealBlocks)

def World.satisfies (w : World) (b : Source) : Prop :=
  0 < w.scale ∧
  w.redBlocks = b.redBlocks ∧ w.tealBlocks = b.tealBlocks ∧
  b.red.contains w.scale w.red ∧ b.teal.contains w.scale w.teal ∧
  ∀ i, (b.cleats i).leftRay.contains w.scale (w.cleats i).leftRay ∧
       (b.cleats i).rightRay.contains w.scale (w.cleats i).rightRay

def World.realizable (w : World) : Prop :=
  0 < w.scale ∧ 0 < w.redBlocks ∧ 0 < w.tealBlocks ∧ 0 < w.result.y

def World.unitApproaches (w : World) : Prop :=
  let q := 10000 * w.scale
  w.red.x * w.red.x + w.red.y * w.red.y = q * q ∧
  w.teal.x * w.teal.x + w.teal.y * w.teal.y = q * q

def World.accepts (w : World) (i : Fin 4) : Prop :=
  0 < det (w.cleats i).leftRay (w.cleats i).rightRay ∧
  0 < det (w.cleats i).leftRay w.result ∧
  0 < det w.result (w.cleats i).rightRay

/-- The two positive rational pulls a/d and b/d must supply the target vector. -/
def PositiveBalance (u v target : Vector) : Prop :=
  ∃ a b d : Int, 0 < a ∧ 0 < b ∧ 0 < d ∧
    a * u.x + b * v.x = d * target.x ∧
    a * u.y + b * v.y = d * target.y

def sameRay (a b : Vector) (s t : Int) : Prop :=
  a.x * t = b.x * s ∧ a.y * t = b.y * s

def samePair (a b : Pair) (s t : Int) : Prop :=
  sameRay a.leftRay b.leftRay s t ∧ sameRay a.rightRay b.rightRay s t

def Retains (o : Nat) (w v : World) : Prop :=
  (o ≠ 1 → sameRay w.red v.red w.scale v.scale) ∧
  (o ≠ 2 → sameRay w.teal v.teal w.scale v.scale) ∧
  (o ≠ 3 → w.redBlocks = v.redBlocks ∧ w.tealBlocks = v.tealBlocks) ∧
  (o ≠ 4 →
    samePair (w.cleats 0) (v.cleats 0) w.scale v.scale ∧
    samePair (w.cleats 1) (v.cleats 1) w.scale v.scale ∧
    samePair (w.cleats 2) (v.cleats 2) w.scale v.scale ∧
    samePair (w.cleats 3) (v.cleats 3) w.scale v.scale)

instance (w : World) : Decidable w.realizable := by
  unfold World.realizable
  infer_instance

instance (w : World) : Decidable w.unitApproaches := by
  unfold World.unitApproaches
  infer_instance

instance (w : World) (i : Fin 4) : Decidable (w.accepts i) := by
  unfold World.accepts
  infer_instance

instance (a b : Vector) (s t : Int) : Decidable (sameRay a b s t) := by
  unfold sameRay
  infer_instance

instance (a b : Pair) (s t : Int) : Decidable (samePair a b s t) := by
  unfold samePair
  infer_instance

instance (o : Nat) (w v : World) : Decidable (Retains o w v) := by
  unfold Retains
  infer_instance

end Mooring
