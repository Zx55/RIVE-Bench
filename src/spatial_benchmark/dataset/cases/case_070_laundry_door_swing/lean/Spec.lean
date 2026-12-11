import SpatialProofs
import Std

namespace LaundrySweep

structure Door where
  glazed : Bool
  beforeDiagonal : Bool
  length : Int
  reachCap : Int
  westCap : Int

structure ObjectMark where
  x : Int
  y : Int
  radius : Int

structure World where
  door : Door
  hamper : ObjectMark
  stool : ObjectMark
  stand : ObjectMark

structure Hits where
  hamper : Prop
  stool : Prop
  stand : Prop

def squared (x y : Int) : Int := x * x + y * y

-- Coordinates are relative to the hinge. Positive y is into the hall
-- and positive x is along the wall toward the latch when closed.
def Inside (d : Door) (p : ObjectMark) : Prop :=
  d.beforeDiagonal = true ∧ 0 < p.x ∧ p.x < p.y ∧
    0 < d.length ∧ squared p.x p.y < d.length * d.length

def EastClear (d : Door) (p : ObjectMark) : Prop := d.reachCap < p.x - p.radius
def ForwardClear (d : Door) (p : ObjectMark) : Prop := d.reachCap < p.y - p.radius
def WestClear (d : Door) (p : ObjectMark) : Prop := p.x + p.radius < -d.westCap
def Outside (d : Door) (p : ObjectMark) : Prop :=
  EastClear d p ∨ ForwardClear d p ∨ WestClear d p

-- At the height of every witnessed object center, the glazed and solid
-- doors both have material along the full centerline. A center point
-- between 45 and 90 degrees and within the leaf length is reached.
-- At all heights, the full moving solid lies inside both cap bounds.
def ContactLaws (d : Door) (p : ObjectMark) (hit : Prop) : Prop :=
  (Inside d p → hit) ∧ (Outside d p → ¬ hit)

def Motion (w : World) (h : Hits) : Prop :=
  ContactLaws w.door w.hamper h.hamper ∧
  ContactLaws w.door w.stool h.stool ∧
  ContactLaws w.door w.stand h.stand

def Verdict (h : Hits) (letter : Fin 4) : Prop :=
  match letter with
  | 0 => h.hamper ∧ ¬ h.stool ∧ ¬ h.stand
  | 1 => h.stool ∧ ¬ h.hamper ∧ ¬ h.stand
  | 2 => h.stand ∧ ¬ h.hamper ∧ ¬ h.stool
  | 3 => ¬ h.hamper ∧ ¬ h.stool ∧ ¬ h.stand

def exactHits (w : World) : Hits :=
  ⟨Inside w.door w.hamper, Inside w.door w.stool, Inside w.door w.stand⟩

structure Band where
  lo : Int
  hi : Int

def inBand (b : Band) (n : Int) : Prop := b.lo ≤ n ∧ n ≤ b.hi

structure ObjectBand where
  x : Band
  y : Band
  r : Band

structure Source where
  glazed : Bool
  len : Band
  reach : Band
  west : Band
  hamper : ObjectBand
  stool : ObjectBand
  stand : ObjectBand

def marks (s : ObjectBand) (p : ObjectMark) : Prop :=
  inBand s.x p.x ∧ inBand s.y p.y ∧ inBand s.r p.radius

def Admits (s : Source) (w : World) : Prop :=
  w.door.glazed = s.glazed ∧ w.door.beforeDiagonal = true ∧
  inBand s.len w.door.length ∧ inBand s.reach w.door.reachCap ∧
  inBand s.west w.door.westCap ∧
  marks s.hamper w.hamper ∧ marks s.stool w.stool ∧ marks s.stand w.stand

def InteriorBand (s : Source) (p : ObjectBand) : Prop :=
  0 < p.x.lo ∧ p.x.hi < p.y.lo ∧ 0 < s.len.lo ∧
  squared p.x.hi p.y.hi < s.len.lo * s.len.lo

def EastBand (s : Source) (p : ObjectBand) : Prop :=
  s.reach.hi < p.x.lo - p.r.hi

def ForwardBand (s : Source) (p : ObjectBand) : Prop :=
  s.reach.hi < p.y.lo - p.r.hi

def WestBand (s : Source) (p : ObjectBand) : Prop :=
  p.x.hi + p.r.hi < -s.west.hi

instance (d : Door) (p : ObjectMark) : Decidable (Inside d p) :=
  inferInstanceAs (Decidable (_ ∧ _ ∧ _ ∧ _ ∧ _))
instance (d : Door) (p : ObjectMark) : Decidable (EastClear d p) := inferInstanceAs (Decidable (_ < _))
instance (d : Door) (p : ObjectMark) : Decidable (ForwardClear d p) := inferInstanceAs (Decidable (_ < _))
instance (d : Door) (p : ObjectMark) : Decidable (WestClear d p) := inferInstanceAs (Decidable (_ < _))
instance (d : Door) (p : ObjectMark) : Decidable (Outside d p) :=
  inferInstanceAs (Decidable (EastClear d p ∨ ForwardClear d p ∨ WestClear d p))
instance (b : Band) (n : Int) : Decidable (inBand b n) :=
  inferInstanceAs (Decidable (_ ≤ _ ∧ _ ≤ _))
instance (s : ObjectBand) (p : ObjectMark) : Decidable (marks s p) :=
  inferInstanceAs (Decidable (inBand s.x p.x ∧ inBand s.y p.y ∧ inBand s.r p.radius))
instance (s : Source) (w : World) : Decidable (Admits s w) :=
  inferInstanceAs (Decidable (w.door.glazed = s.glazed ∧ w.door.beforeDiagonal = true ∧
    inBand s.len w.door.length ∧ inBand s.reach w.door.reachCap ∧
    inBand s.west w.door.westCap ∧ marks s.hamper w.hamper ∧
    marks s.stool w.stool ∧ marks s.stand w.stand))
instance (s : Source) (p : ObjectBand) : Decidable (InteriorBand s p) :=
  inferInstanceAs (Decidable (_ < _ ∧ _ < _ ∧ _ < _ ∧ _ < _))
instance (s : Source) (p : ObjectBand) : Decidable (EastBand s p) := inferInstanceAs (Decidable (_ < _))
instance (s : Source) (p : ObjectBand) : Decidable (ForwardBand s p) := inferInstanceAs (Decidable (_ < _))
instance (s : Source) (p : ObjectBand) : Decidable (WestBand s p) := inferInstanceAs (Decidable (_ < _))

instance (w : World) (letter : Fin 4) : Decidable (Verdict (exactHits w) letter) := by
  match letter with
  | 0 => exact inferInstanceAs (Decidable (Inside w.door w.hamper ∧ ¬ Inside w.door w.stool ∧ ¬ Inside w.door w.stand))
  | 1 => exact inferInstanceAs (Decidable (Inside w.door w.stool ∧ ¬ Inside w.door w.hamper ∧ ¬ Inside w.door w.stand))
  | 2 => exact inferInstanceAs (Decidable (Inside w.door w.stand ∧ ¬ Inside w.door w.hamper ∧ ¬ Inside w.door w.stool))
  | 3 => exact inferInstanceAs (Decidable (¬ Inside w.door w.hamper ∧ ¬ Inside w.door w.stool ∧ ¬ Inside w.door w.stand))

end LaundrySweep
