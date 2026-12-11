import SpatialProofs
import Std

namespace BenchSweeper

structure Rect where
  left : Int
  right : Int
  back : Int
  front : Int
  deriving DecidableEq

structure Band where
  lo : Int
  hi : Int

structure UncertainMouth where
  left : Band
  right : Band
  back : Band
  front : Band

structure Sweeper where
  workingShoe : Int
  serviceShoe : Int
  serviceLeft : Int
  serviceRight : Int
  bladeY : Int

/-- The rail only translates the rigid shoe and blade. -/
def projected (s : Sweeper) : Rect :=
  ⟨s.workingShoe + (s.serviceLeft - s.serviceShoe),
   s.workingShoe + (s.serviceRight - s.serviceShoe), s.bladeY, s.bladeY⟩

/-- All of the blade's horizontal extent has a clear drop inside the open mouth. -/
def covers (mouth edge : Rect) : Prop :=
  mouth.left < edge.left ∧ edge.right < mouth.right ∧ mouth.back < edge.back ∧
  edge.front < mouth.front

instance (mouth edge : Rect) : Decidable (covers mouth edge) :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _))

/-- A conservative axis-aligned hull enclosing every point of the edge. -/
def encloses (outer inner : Rect) : Prop :=
  outer.left ≤ inner.left ∧ inner.right ≤ outer.right ∧ outer.back ≤ inner.back ∧
  inner.front ≤ outer.front

instance (outer inner : Rect) : Decidable (encloses outer inner) :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _))

def innerMouth (b : UncertainMouth) : Rect :=
  ⟨b.left.hi, b.right.lo, b.back.hi, b.front.lo⟩

def outerMouth (b : UncertainMouth) : Rect :=
  ⟨b.left.lo, b.right.hi, b.back.lo, b.front.hi⟩

def agrees (b : UncertainMouth) (mouth : Rect) : Prop :=
  encloses (outerMouth b) mouth ∧ encloses mouth (innerMouth b)

instance (b : UncertainMouth) (mouth : Rect) : Decidable (agrees b mouth) :=
  inferInstanceAs (Decidable (_ ∧ _))

def ordered (edge : Rect) : Prop :=
  edge.left ≤ edge.right ∧ edge.back ≤ edge.front

instance (edge : Rect) : Decidable (ordered edge) :=
  inferInstanceAs (Decidable (edge.left ≤ edge.right ∧ edge.back ≤ edge.front))

def disjoint (a b : Rect) : Prop :=
  a.right < b.left ∨ b.right < a.left ∨ a.front < b.back ∨ b.front < a.back

instance (a b : Rect) : Decidable (disjoint a b) :=
  inferInstanceAs (Decidable (_ ∨ _ ∨ _ ∨ _))

end BenchSweeper
