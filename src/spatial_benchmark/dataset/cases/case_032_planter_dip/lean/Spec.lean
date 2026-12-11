import SpatialProofs
import Std

namespace PlanterDip

structure Band where
  lo : Int
  hi : Int

def contains (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

instance (b : Band) (x : Int) : Decidable (contains b x) :=
  inferInstanceAs (Decidable (b.lo ≤ x ∧ x ≤ b.hi))

def product (a b : Band) : Band := ⟨a.lo * b.lo, a.hi * b.hi⟩

structure Reading where
  length : Int
  depth : Int
  rise : Int
  faceLength : Int
  faceHeight : Int

structure SourceBand where
  length : Band
  depth : Band
  rise : Band
  faceLength : Band
  faceHeight : Band

def displacement (r : Reading) : Int := r.length * r.depth * r.rise
def frontArea (r : Reading) : Int := r.faceLength * r.faceHeight

def volumeBand (r : SourceBand) : Band := product (product r.length r.depth) r.rise
def faceBand (r : SourceBand) : Band := product r.faceLength r.faceHeight

def observed (b : SourceBand) (x : Reading) : Prop :=
  contains b.length x.length ∧ contains b.depth x.depth ∧ contains b.rise x.rise ∧
  contains b.faceLength x.faceLength ∧ contains b.faceHeight x.faceHeight

instance (b : SourceBand) (x : Reading) : Decidable (observed b x) :=
  inferInstanceAs (Decidable (contains b.length x.length ∧ contains b.depth x.depth ∧
    contains b.rise x.rise ∧ contains b.faceLength x.faceLength ∧ contains b.faceHeight x.faceHeight))

def nonnegative (b : SourceBand) : Prop :=
  0 ≤ b.length.lo ∧ 0 ≤ b.depth.lo ∧ 0 ≤ b.rise.lo ∧ 0 < b.faceLength.lo ∧ 0 < b.faceHeight.lo

instance (b : SourceBand) : Decidable (nonnegative b) :=
  inferInstanceAs (Decidable (0 ≤ b.length.lo ∧ 0 ≤ b.depth.lo ∧ 0 ≤ b.rise.lo ∧ 0 < b.faceLength.lo ∧ 0 < b.faceHeight.lo))

-- Twice the target coordinate is volume / frontArea. A bisector is (a + b) / 2.
-- After multiplying by the positive front area, a division-free strict comparison remains.
def nearer (volume faceArea a b : Int) : Prop :=
  (a < b ∧ volume < faceArea * (a + b)) ∨ (b < a ∧ faceArea * (a + b) < volume)

instance (v f a b : Int) : Decidable (nearer v f a b) :=
  inferInstanceAs (Decidable ((a < b ∧ v < f * (a + b)) ∨ (b < a ∧ f * (a + b) < v)))

def closest (r : Reading) (p : Fin 4 → Int) (i : Fin 4) : Prop :=
  ∀ j, i ≠ j → nearer (displacement r) (frontArea r) (p i) (p j)

instance (r : Reading) (p : Fin 4 → Int) (i : Fin 4) : Decidable (closest r p i) :=
  inferInstanceAs (Decidable (∀ j : Fin 4, i ≠ j → nearer (displacement r) (frontArea r) (p i) (p j)))

def robustNear (volume faceArea a b : Band) : Prop :=
  (a.hi < b.lo ∧ volume.hi < faceArea.lo * (a.lo + b.lo)) ∨
  (b.hi < a.lo ∧ faceArea.hi * (a.hi + b.hi) < volume.lo)

instance (v f a b : Band) : Decidable (robustNear v f a b) :=
  inferInstanceAs (Decidable ((a.hi < b.lo ∧ v.hi < f.lo * (a.lo + b.lo)) ∨
    (b.hi < a.lo ∧ f.hi * (a.hi + b.hi) < v.lo)))

end PlanterDip
