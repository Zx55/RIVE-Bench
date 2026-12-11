import SpatialProofs
import Lean

namespace Beacon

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

structure Pair where
  creamRate : Int
  redAhead : Int
  deriving DecidableEq

structure PairBand where
  creamRate : Int
  redAhead : Band

structure Exhibit where
  scale : Int
  sweep : Int
  redRate : Int
  pairs : Fin 4 → Pair

structure Source where
  sweep : Band
  redRate : Int
  pairs : Fin 4 → PairBand

def Exhibit.fits (w : Exhibit) (s : Source) : Prop :=
  0 < w.scale ∧ s.sweep.contains w.scale w.sweep ∧ w.redRate = s.redRate ∧
  ∀ i, (w.pairs i).creamRate = (s.pairs i).creamRate ∧
       (s.pairs i).redAhead.contains w.scale (w.pairs i).redAhead

instance (w : Exhibit) (s : Source) : Decidable (w.fits s) := by
  unfold Exhibit.fits
  infer_instance

def RelativeSpeed (r k : Int) : Int := if k < r then r-k else k-r

def turnsFurtherToZero (red cream ahead scale : Int) : Int :=
  if cream < red then 360000*scale-ahead else ahead

def Exhibit.speed (w : Exhibit) (i : Fin 4) : Int :=
  RelativeSpeed w.redRate (w.pairs i).creamRate

def Source.speed (s : Source) (i : Fin 4) : Int :=
  RelativeSpeed s.redRate (s.pairs i).creamRate

def Exhibit.nextGap (w : Exhibit) (i : Fin 4) : Int :=
  turnsFurtherToZero w.redRate (w.pairs i).creamRate (w.pairs i).redAhead w.scale

def Source.nextGap (s : Source) (i : Fin 4) : Band :=
  if (s.pairs i).creamRate < s.redRate then
    (Band.mk 360000 360000).sub (s.pairs i).redAhead
  else (s.pairs i).redAhead

def Source.coverage (s : Source) (i : Fin 4) : Band :=
  (Band.mk (s.speed i) (s.speed i)).mul s.sweep

-- Progress p/q is positive and strictly interior to the one crank stroke.
-- With a nonzero initial phase separation, the first possible simultaneous
-- alignment is the start gap travelled in the signed closing direction.
def Reaches (speed sweep nextGap : Int) : Prop :=
  ∃ p q : Int, 0 < p ∧ 0 < q ∧ p < q*sweep ∧ speed*p = q*nextGap

def Aligns (w : Exhibit) (i : Fin 4) : Prop :=
  Reaches (w.speed i) w.sweep (w.nextGap i)

def Retains (missing : Nat) (w v : Exhibit) : Prop :=
  w.scale = v.scale ∧
  (missing ≠ 1 → w.sweep = v.sweep) ∧
  (missing ≠ 2 → w.pairs 0 = v.pairs 0 ∧ w.pairs 1 = v.pairs 1) ∧
  (missing ≠ 3 → w.pairs 2 = v.pairs 2 ∧ w.pairs 3 = v.pairs 3) ∧
  (missing ≠ 4 → w.redRate = v.redRate)

instance (n : Nat) (w v : Exhibit) : Decidable (Retains n w v) := by
  unfold Retains
  infer_instance

end Beacon
