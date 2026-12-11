import SpatialProofs

namespace KeyholeRelease

open SpatialProofs

abbrev Option := Fin 4

structure Pair (α : Type) where
  left : α
  right : α

structure Scene (α : Type) where
  shelf : Option → Pair α

abbrev World := Scene Int
abbrev Observation := Scene Interval

/-- Includes the physical side stops. All distances are in millimetres. -/
def At (w : World) (k : Option) (s r : Int) : Prop :=
  -360 ≤ s ∧ s ≤ 360 ∧
  (w.shelf k).left - r ≤ s ∧ s ≤ (w.shelf k).left + r ∧
  (w.shelf k).right - r ≤ s ∧ s ≤ (w.shelf k).right + r

def CanWithin (w : World) (k : Option) (r : Int) : Prop :=
  let t := w.shelf k
  max (-360) (max (t.left - r) (t.right - r)) ≤
    min 360 (min (t.left + r) (t.right + r))

instance (w : World) (k : Option) (r : Int) : Decidable (CanWithin w k r) := by
  unfold CanWithin
  infer_instance

def LeftSeen (e : Observation) (w : World) : Prop :=
  ∀ k, (e.shelf k).left.Contains (w.shelf k).left

def RightSeen (e : Observation) (w : World) : Prop :=
  ∀ k, (e.shelf k).right.Contains (w.shelf k).right

def Admits (e : Observation) (w : World) : Prop :=
  LeftSeen e w ∧ RightSeen e w

def Predicts (e : Observation) (k : Option) (s : Int) : Prop :=
  0 ≤ s ∧ s ≤ 360 ∧
  (e.shelf k).left.hi - 33 ≤ s ∧ s ≤ (e.shelf k).left.lo + 33 ∧
  (e.shelf k).right.hi - 33 ≤ s ∧ s ≤ (e.shelf k).right.lo + 33

instance (e : Observation) (k : Option) (s : Int) : Decidable (Predicts e k s) := by
  unfold Predicts
  infer_instance

def TooFar (e : Observation) (k : Option) : Prop :=
  (e.shelf k).left.hi + 63 < (e.shelf k).right.lo - 63 ∨
  (e.shelf k).right.hi + 63 < (e.shelf k).left.lo - 63

instance (e : Observation) (k : Option) : Decidable (TooFar e k) := by
  unfold TooFar
  infer_instance

/-- Whole-disc clearance at 33 mm. The 18.5 mm horizontal chord excludes
    translations above 63 mm at every admissible plate, even with the neck. -/
def HardwareGuard (headLo headHi holeLo holeHi neckLo neckHi : Int) : Prop :=
  9 < neckLo ∧ 33 + headHi < holeLo ∧ 61 ≤ holeLo ∧ 2 * neckHi < 37 ∧
    37 * 37 + 8 * 8 < (2 * headLo) * (2 * headLo) ∧
    (2 * holeHi) * (2 * holeHi) < 37 * 37 + 134 * 134

instance (a b c d e f : Int) : Decidable (HardwareGuard a b c d e f) := by
  unfold HardwareGuard
  infer_instance

/-- A scale of any positive integer represents all rational interior
    locations. The alternatives are inclusion in a continuous rectangular
    neck and inclusion in the circular exit, respectively. -/
def ShankFree (required position scale : Int) : Prop :=
  (0 ≤ position ∧ position + 9 * scale ≤ required * scale) ∨
  (required * scale - 52 * scale ≤ position ∧ position ≤ required * scale + 52 * scale)

def MotionFree (w : World) (k : Option) (position scale : Int) : Prop :=
  -360 * scale ≤ position ∧ position ≤ 360 * scale ∧
  ShankFree (w.shelf k).left position scale ∧ ShankFree (w.shelf k).right position scale

end KeyholeRelease
