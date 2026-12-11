import SpatialProofs

namespace WateringWand

inductive Pick
  | a | b | c | d
  deriving DecidableEq, Repr

structure Point where
  x : Int
  y : Int
  z : Int

structure World where
  bead : Point
  length : Int
  eye : Pick → Point

structure Band where
  lo : Int
  hi : Int

def In (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

def add (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩
def sub (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩
def sq (x : Int) : Int := x * x

def sqBand (a : Band) : Band :=
  let lo := if 0 ≤ a.lo then sq a.lo else if a.hi ≤ 0 then sq a.hi else 0
  ⟨lo, max (sq a.lo) (sq a.hi)⟩

structure Region where
  x : Band
  y : Band
  z : Band

def inside (r : Region) (p : Point) : Prop := In r.x p.x ∧ In r.y p.y ∧ In r.z p.z

structure HalfPlane where
  a : Int
  b : Int
  c : Int
  cap : Int

def within (p : Point) (k : HalfPlane) : Prop := k.a * p.x + k.b * p.y + k.c * p.z ≤ k.cap

def allPlanes (p : Point) : List HalfPlane → Prop
  | [] => True
  | k :: ks => within p k ∧ allPlanes p ks

structure Evidence where
  rays : List HalfPlane
  length : Band
  eye : Pick → Region

def admits (e : Evidence) (w : World) : Prop :=
  allPlanes w.bead e.rays ∧ In e.length w.length ∧ ∀ p, inside (e.eye p) (w.eye p)

def distSq (a b : Point) : Int := sq (a.x - b.x) + sq (a.y - b.y) + sq (a.z - b.z)

def reach (w : World) (q : Pick) : Prop := distSq (w.eye q) w.bead ≤ sq w.length

def distanceBand (eyes target : Region) : Band :=
  add (add (sqBand (sub eyes.x target.x)) (sqBand (sub eyes.y target.y)))
    (sqBand (sub eyes.z target.z))

end WateringWand
