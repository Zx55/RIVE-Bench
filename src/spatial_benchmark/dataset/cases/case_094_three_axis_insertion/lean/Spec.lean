import SpatialProofs

namespace TubeInsertion

structure Point where
  x : Int
  y : Int
  z : Int

structure World where
  p0 : Point
  p1 : Point
  p2 : Point
  p3 : Point
  p4 : Point
  p5 : Point
  drop : Int
  knee : Int
  slide : Int
  a : Point
  b : Point
  c : Point
  d : Point

inductive Option where | a | b | c | d

def center (w : World) : Option → Point
  | .a => w.a | .b => w.b | .c => w.c | .d => w.d

def axisMargin (a b probe u v : Int) : Int :=
  min (max a b + max u v + 39 - probe)
    (probe + 39 - min a b - min u v)

/-- The two endpoints are of one axis-parallel stage, not of the whole dogleg. -/
def signedBox (p q probe u v : Point) : Int :=
  min (axisMargin p.x q.x probe.x u.x v.x)
    (min (axisMargin p.y q.y probe.y u.y v.y)
      (axisMargin p.z q.z probe.z u.z v.z))

def scoreAt (w : World) (probe u v : Point) : Int :=
  max (signedBox w.p0 w.p1 probe u v)
    (max (signedBox w.p1 w.p2 probe u v)
      (max (signedBox w.p2 w.p3 probe u v)
        (max (signedBox w.p3 w.p4 probe u v) (signedBox w.p4 w.p5 probe u v))))

def score (w : World) (probe : Point) : Int :=
  let upper : Point := ⟨0, 0, 0⟩
  let beforeTransfer : Point := ⟨0, 0, -w.knee⟩
  let afterTransfer : Point := ⟨w.slide, 0, -w.knee⟩
  let lower : Point := ⟨w.slide, 0, -w.drop⟩
  max (scoreAt w probe upper beforeTransfer)
    (max (scoreAt w probe beforeTransfer afterTransfer)
      (scoreAt w probe afterTransfer lower))

def outcome (w : World) (k : Option) : Prop := 0 ≤ score w (center w k)

instance (w : World) (k : Option) : Decidable (outcome w k) := by unfold outcome; infer_instance

structure Band where
  lo : Int
  hi : Int

def Contains (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi
instance (b : Band) (x : Int) : Decidable (Contains b x) := by unfold Contains; infer_instance

structure Evidence where
  a : Band
  b : Band
  c : Band
  d : Band

def Admits (e : Evidence) (w : World) : Prop :=
  Contains e.a (score w w.a) ∧ Contains e.b (score w w.b) ∧
  Contains e.c (score w w.c) ∧ Contains e.d (score w w.d)

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

end TubeInsertion
