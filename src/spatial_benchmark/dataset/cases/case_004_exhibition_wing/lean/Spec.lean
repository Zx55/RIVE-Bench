import SpatialProofs

namespace ExhibitionWing

inductive Bridge
  | first | middle | last
  deriving DecidableEq, Repr

inductive Pick
  | a | b | c | d
  deriving DecidableEq, Repr

-- A common positive denominator allows every rational position, rather than
-- restricting the lamp or mat centers to the grout lattice.
structure Band where
  lo : Int
  hi : Int

def In (b : Band) (d n : Int) : Prop := d * b.lo ≤ n ∧ n ≤ d * b.hi

instance (b : Band) (d n : Int) : Decidable (In b d n) :=
  inferInstanceAs (Decidable (d * b.lo ≤ n ∧ n ≤ d * b.hi))

structure World where
  lamp : Int
  steps : Bridge → Int
  mat : Pick → Int
  toward : Pick → Bool

structure Seen where
  firstView : Band
  secondView : Band
  step : Bridge → Band
  mat : Pick → Band
  toward : Pick → Bool

structure FitsAt (e : Seen) (d : Int) (w : World) : Prop where
  first : In e.firstView d w.lamp
  second : In e.secondView d w.lamp
  steps : ∀ k, In (e.step k) 1 (1000 * w.steps k)
  mats : ∀ p, In (e.mat p) d (w.mat p)
  headings : ∀ p, w.toward p = e.toward p

def shift (steps : Bridge → Int) : Int :=
  1000 * (steps .first + steps .middle + steps .last)

def recovered (e : Seen) (steps : Bridge → Int) : Band :=
  ⟨max e.firstView.lo e.secondView.lo + shift steps,
   min e.firstView.hi e.secondView.hi + shift steps⟩

def foyer (w : World) (d : Int) : Int := w.lamp + d * shift w.steps

def left (w : World) (d : Int) (p : Pick) : Prop :=
  if w.toward p then foyer w d < w.mat p else w.mat p < foyer w d

instance (w : World) (d : Int) (p : Pick) : Decidable (left w d p) :=
  inferInstanceAs
    (Decidable (if w.toward p then foyer w d < w.mat p else w.mat p < foyer w d))

end ExhibitionWing
