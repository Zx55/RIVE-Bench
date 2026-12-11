import SpatialProofs

namespace ListeningDesk

inductive Pick
  | a | b | c | d
  deriving DecidableEq

inductive Lane
  | left | right
  deriving DecidableEq

structure Point where
  x : Int
  y : Int

structure World where
  inlet : Lane
  crossed : Bool
  plug : Lane → Point
  marker : Pick → Point

def terminal (inlet : Lane) (crossed : Bool) : Lane :=
  if crossed then
    match inlet with
    | .left => .right
    | .right => .left
  else inlet

def selected (w : World) : Point := w.plug (terminal w.inlet w.crossed)

def square (x : Int) : Int := x * x

def distance (w : World) (p : Pick) : Int :=
  square ((w.marker p).x - (selected w).x) + square ((w.marker p).y - (selected w).y)

def nearest (w : World) (p : Pick) : Prop :=
  ∀ q, p ≠ q → distance w p < distance w q

structure Band where
  lo : Int
  hi : Int

def In (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

structure Bounds where
  x : Band
  y : Band

def Contains (b : Bounds) (p : Point) : Prop := In b.x p.x ∧ In b.y p.y

structure Seen where
  inlet : Lane
  crossed : Bool
  plug : Lane → Bounds
  marker : Pick → Bounds

def admits (e : Seen) (w : World) : Prop :=
  w.inlet = e.inlet ∧ w.crossed = e.crossed ∧
    (∀ lane, Contains (e.plug lane) (w.plug lane)) ∧
    (∀ p, Contains (e.marker p) (w.marker p))

def sum (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩

def minus (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def squareBand (a : Band) : Band :=
  let low := if 0 ≤ a.lo then square a.lo else if a.hi ≤ 0 then square a.hi else 0
  ⟨low, max (square a.lo) (square a.hi)⟩

def distanceBand (e : Seen) (p : Pick) : Band :=
  let target := e.plug (terminal e.inlet e.crossed)
  sum (squareBand (minus (e.marker p).x target.x)) (squareBand (minus (e.marker p).y target.y))

end ListeningDesk
