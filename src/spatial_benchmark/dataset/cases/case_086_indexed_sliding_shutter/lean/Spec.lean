import SpatialProofs

namespace IndexedShutter

structure Fixture where
  low : Int
  high : Int
  firstPeriod : Int
  secondPeriod : Int
  firstPhase : Int
  secondPhase : Int
  openings : List Int
  guides : List Int
  deriving DecidableEq

def sameFixture (a b : Fixture) : Prop := a = b

instance (a b : Fixture) : Decidable (sameFixture a b) := by
  unfold sameFixture
  infer_instance

def AtPosition (f : Fixture) (n : Int) : Prop :=
  f.low ≤ n ∧ n ≤ f.high ∧ n % f.firstPeriod = f.firstPhase ∧ n % f.secondPeriod = f.secondPhase

instance (f : Fixture) (n : Int) : Decidable (AtPosition f n) := by
  unfold AtPosition
  infer_instance

def passes (f : Fixture) (n : Int) (i : Nat) : Bool :=
  f.openings.any (fun site => site + n == f.guides[i]?.getD 0)

def signature (f : Fixture) (n : Int) : List Bool :=
  [0, 1, 2, 3].map (passes f n)

end IndexedShutter
