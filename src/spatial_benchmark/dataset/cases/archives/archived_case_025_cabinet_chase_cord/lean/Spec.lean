import SpatialProofs
import Std

namespace ChaseCord

structure Measures where
  outer : Int
  front : Int
  rear : Int
  low : Int
  high : Int

def span (w : Measures) : Int := w.outer - w.front - w.rear
def rise (w : Measures) : Int := w.high - w.low
def quadrance (x y : Int) : Int := x * x + y * y
def cordSquare (w : Measures) : Int := quadrance (span w) (rise w)

def Fits (w : Measures) (length : Int) : Prop :=
  0 ≤ length ∧ cordSquare w ≤ length * length

def Shortest (w : Measures) (options : Fin 4 → Int) (i : Fin 4) : Prop :=
  Fits w (options i) ∧ ∀ j, options j < options i → ¬ Fits w (options j)

structure Band where
  lo : Int
  hi : Int

def inBand (b : Band) (n : Int) : Prop := b.lo ≤ n ∧ n ≤ b.hi

structure Source where
  outer : Band
  front : Band
  rear : Band
  low : Band
  high : Band

def Admits (s : Source) (w : Measures) : Prop :=
  inBand s.outer w.outer ∧ inBand s.front w.front ∧ inBand s.rear w.rear ∧
  inBand s.low w.low ∧ inBand s.high w.high

def spanLow (s : Source) : Int := s.outer.lo - s.front.hi - s.rear.hi
def spanHigh (s : Source) : Int := s.outer.hi - s.front.lo - s.rear.lo
def riseLow (s : Source) : Int := s.high.lo - s.low.hi
def riseHigh (s : Source) : Int := s.high.hi - s.low.lo
def Valid (s : Source) : Prop := 0 ≤ spanLow s ∧ 0 ≤ riseLow s

def EnoughEvery (s : Source) (n : Int) : Prop :=
  0 ≤ n ∧ quadrance (spanHigh s) (riseHigh s) ≤ n * n

def TooShortEvery (s : Source) (n : Int) : Prop :=
  n * n < quadrance (spanLow s) (riseLow s)

instance (b : Band) (n : Int) : Decidable (inBand b n) :=
  inferInstanceAs (Decidable (_ ≤ _ ∧ _ ≤ _))
instance (w : Measures) (n : Int) : Decidable (Fits w n) :=
  inferInstanceAs (Decidable (0 ≤ n ∧ cordSquare w ≤ n * n))
instance (w : Measures) (c : Fin 4 → Int) (i : Fin 4) : Decidable (Shortest w c i) :=
  inferInstanceAs (Decidable (Fits w (c i) ∧ ∀ (j : Fin 4), c j < c i → ¬ Fits w (c j)))
instance (s : Source) (w : Measures) : Decidable (Admits s w) :=
  inferInstanceAs (Decidable (inBand s.outer w.outer ∧ inBand s.front w.front ∧
    inBand s.rear w.rear ∧ inBand s.low w.low ∧ inBand s.high w.high))
instance (s : Source) : Decidable (Valid s) :=
  inferInstanceAs (Decidable (_ ≤ _ ∧ _ ≤ _))
instance (s : Source) (n : Int) : Decidable (EnoughEvery s n) :=
  inferInstanceAs (Decidable (_ ≤ _ ∧ _ ≤ _))
instance (s : Source) (n : Int) : Decidable (TooShortEvery s n) :=
  inferInstanceAs (Decidable (_ < _))

end ChaseCord
