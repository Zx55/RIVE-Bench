import SpatialProofs

namespace GalleryCasing

inductive Pick
  | a | b | c | d
  deriving DecidableEq, Repr

structure Point where
  x : Int
  y : Int

structure World where
  total : Int
  green : Int
  blue : Int
  transverse : Int
  socket : Pick → Point

def coreRight (w : World) : Int := w.total - w.blue

def centerX2 (w : World) : Int := w.green + coreRight w

def validCore (w : World) : Prop :=
  0 < w.green ∧ 0 < w.blue ∧ w.green < coreRight w ∧ coreRight w < w.total

def Box.square (x : Int) : Int := x * x

def distance4 (w : World) (p : Pick) : Int :=
  Box.square (2 * (w.socket p).x - centerX2 w) +
  Box.square (2 * ((w.socket p).y - w.transverse))

def nearest (w : World) (p : Pick) : Prop :=
  ∀ q, p ≠ q → distance4 w p < distance4 w q

structure Band where
  lo : Int
  hi : Int

def In (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

def add (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩

def sub (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def twice (a : Band) : Band := ⟨2 * a.lo, 2 * a.hi⟩

def sqBand (a : Band) : Band :=
  let lo := if 0 ≤ a.lo then Box.square a.lo else if a.hi ≤ 0 then Box.square a.hi else 0
  ⟨lo, max (Box.square a.lo) (Box.square a.hi)⟩

structure FloorPoint where
  x : Band
  y : Band

structure Seen where
  total : Band
  green : Band
  blue : Band
  transverse : Band
  socket : Pick → FloorPoint

def admits (e : Seen) (w : World) : Prop :=
  In e.total w.total ∧ In e.green w.green ∧ In e.blue w.blue ∧
  In e.transverse w.transverse ∧
  ∀ p, In (e.socket p).x (w.socket p).x ∧ In (e.socket p).y (w.socket p).y

def centerBand (e : Seen) : Band :=
  add e.green (sub e.total e.blue)

def axialBand (e : Seen) (p : Pick) : Band :=
  sub (twice (e.socket p).x) (centerBand e)

def acrossBand (e : Seen) (p : Pick) : Band :=
  twice (sub (e.socket p).y e.transverse)

def distanceBand (e : Seen) (p : Pick) : Band :=
  add (sqBand (axialBand e p)) (sqBand (acrossBand e p))

end GalleryCasing
