import SpatialProofs

namespace IndexedRail

abbrev Stop := Nat
abbrev State := Stop × Stop

def pair (a b : Stop) : State := (a, b)

def edges (returns : Bool) : List State :=
  [(0,1), (2,3), (4,5), (6,7), (0,4), (3,7)] ++
    (if returns then [(1,5), (2,6)] else [(1,2), (5,6)])

def leg (returns : Bool) (a b : Stop) : Bool :=
  (a == b) || (edges returns).contains (a,b) || (edges returns).contains (b,a)

def pulse (returns : Bool) (state next : State) : Bool :=
  leg returns state.1 next.1 && leg returns state.2 next.2 &&
    (next.1 != next.2) && (next != (state.2, state.1))

def orderless (a b : State) : Bool := (a == b) || (a == (b.2,b.1))

def possibilities : List State :=
  (List.range 8).flatMap fun a => (List.range 8).map fun b => (a,b)

def visit (returns : Bool) (state observation : State) : List State :=
  possibilities.filter fun next => pulse returns state next && orderless next observation

def propagate (returns : Bool) : List State → List State → List State
  | states, [] => states
  | states, observed :: rest =>
      propagate returns (states.flatMap fun current => visit returns current observed) rest

def identities (returns : Bool) (initial : State) (later : List State) : List Stop :=
  (propagate returns [initial] later).map Prod.fst

def valid (returns : Bool) : List State → Bool
  | a :: b :: more => pulse returns a b && valid returns (b :: more)
  | _ => true

structure Band where
  lo : Int
  hi : Int

def In (band : Band) (x : Int) : Prop := band.lo ≤ x ∧ x ≤ band.hi

def add (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩

def difference (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def square (x : Int) : Int := x * x

def sqBand (a : Band) : Band :=
  let low := if 0 ≤ a.lo then square a.lo else if a.hi ≤ 0 then square a.hi else 0
  ⟨low, max (square a.lo) (square a.hi)⟩

structure Point where
  x : Int
  y : Int

structure Box where
  x : Band
  y : Band

def Contains (b : Box) (p : Point) : Prop := In b.x p.x ∧ In b.y p.y

def d2 (p q : Point) : Int := square (p.x - q.x) + square (p.y - q.y)

def d2Band (p q : Box) : Band :=
  add (sqBand (difference p.x q.x)) (sqBand (difference p.y q.y))

inductive Pad | a | b | c | d
  deriving DecidableEq, Repr

def stopPoint : Stop → Point
  | 0 => ⟨0,-450⟩
  | 1 => ⟨800,-450⟩
  | 2 => ⟨2220,-450⟩
  | 3 => ⟨3020,-450⟩
  | 4 => ⟨0,450⟩
  | 5 => ⟨800,450⟩
  | 6 => ⟨2220,450⟩
  | _ => ⟨3020,450⟩

structure World where
  returns : Bool
  run : List State
  endStop : Stop
  radius : Int
  clockwise : Bool
  pads : Pad → Point

def relative (p center : Point) : Point := ⟨p.x-center.x, p.y-center.y⟩
def cross (a b : Point) : Int := a.x*b.y-a.y*b.x
def dot (a b : Point) : Int := a.x*b.x+a.y*b.y
def dotSq (a : Point) : Int := dot a a

def firstHalf (a : Point) : Bool := decide (0 < a.y ∨ a.y = 0 ∧ 0 ≤ a.x)
def orient (clockwise : Bool) (a : Point) : Point :=
  if clockwise then ⟨a.x,-a.y⟩ else a

def betweenFromHome (q target : Point) : Bool :=
  (firstHalf q && !(firstHalf target)) ||
    ((firstHalf q == firstHalf target) && decide (0 ≤ cross q target))

def rayClear (q axis : Point) : Bool :=
  if dot q axis ≤ 0 then decide (48*48 < dotSq q)
  else decide (48*48*dotSq axis < square (cross q axis))

/-- Sufficient radial clearance beyond the pad, expressed without square roots. -/
def beyondPad (q axis : Point) : Bool :=
  let excess := dotSq q - dotSq axis - 48*48
  decide (0 < excess ∧ 4*48*48*dotSq axis < square excess)

/-- The post outside the inboard radius is harmless. For the bounded worlds
    with an inside post, use its bearing and distances from the two extreme rays. -/
def sweepClear (w : World) (pad : Pad) : Bool :=
  let center := stopPoint w.endStop
  let q := orient w.clockwise (relative ⟨3010, -580⟩ center)
  let target := orient w.clockwise (relative (w.pads pad) center)
  if (220+48)*(220+48) < dotSq q then beyondPad q target || rayClear q target
  else !betweenFromHome q target && rayClear q ⟨1,0⟩ && rayClear q target

def reaches (w : World) (pad : Pad) : Prop :=
  d2 (stopPoint w.endStop) (w.pads pad) ≤ square w.radius ∧ sweepClear w pad = true

def choices (w : World) : List Pad :=
  [Pad.a, Pad.b, Pad.c, Pad.d].filter fun p =>
    decide (d2 (stopPoint w.endStop) (w.pads p) ≤ square w.radius) && sweepClear w p


def orderedKey (state : State) : List Int :=
  [Int.ofNat state.1, Int.ofNat state.2]

def anonymousKey (state : State) : List Int :=
  orderedKey (min state.1 state.2, max state.1 state.2)

def cameraEvidence (w : World) (role : Nat) : List Int :=
  match role with
  | 1 => orderedKey (w.run[0]?.getD (0,0))
  | 2 => [if w.returns then 1 else 0]
  | 3 => anonymousKey (w.run[1]?.getD (0,0))
  | 4 => anonymousKey (w.run[2]?.getD (0,0))
  | 5 => anonymousKey (w.run[3]?.getD (0,0))
  | 6 => [w.radius, if w.clockwise then 1 else 0]
  | _ => [Pad.a, Pad.b, Pad.c, Pad.d].flatMap fun p => [(w.pads p).x, (w.pads p).y]

end IndexedRail
