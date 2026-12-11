import SpatialProofs

namespace ThreeSeat

structure Lane where
  nearX : Int
  nearY : Int
  top : Int
  peakX : Int
  rise : Int

structure World where
  leftIdle : Int
  rightIdle : Int
  leftTravel : Int
  rightTravel : Int
  rear : Int
  frontSpan : Int
  rearRun : Int
  rearY : Int
  a : Lane
  b : Lane
  c : Lane
  d : Lane

inductive Option where
  | a | b | c | d

def lane (w : World) : Option → Lane
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

def left (w : World) := w.leftIdle + w.leftTravel
def right (w : World) := w.rightIdle + w.rightTravel

-- The three seats determine one plane. Scale by the positive front and rear spans.
def scoreAt (w : World) (p : Lane) (x riseOfCarrier : Int) : Int :=
  let l := left w
  let rise := right w - l
  (l - p.top - riseOfCarrier) * w.frontSpan * w.rearRun +
    rise * p.nearY * w.rearRun +
    (w.rear - l) * x * w.frontSpan -
    rise * w.rearY * x

/-- Each segment between grade changes has affine clearance. Flat portions
    other than the stop are higher by the positive guard slope. -/
def score (w : World) (o : Option) : Int :=
  let p := lane w o
  min (scoreAt w p p.nearX 0) (scoreAt w p p.peakX p.rise)

def outcome (w : World) (o : Option) := 0 < score w o

instance (w : World) (o : Option) : Decidable (outcome w o) := by
  unfold outcome
  infer_instance

structure Band where
  lo : Int
  hi : Int

def Contains (b : Band) (x : Int) := b.lo ≤ x ∧ x ≤ b.hi

instance (b : Band) (x : Int) : Decidable (Contains b x) := by
  unfold Contains
  infer_instance

structure Evidence where
  a : Band
  b : Band
  c : Band
  d : Band

def Admits (e : Evidence) (w : World) :=
  Contains e.a (score w .a) ∧ Contains e.b (score w .b) ∧
  Contains e.c (score w .c) ∧ Contains e.d (score w .d)

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

end ThreeSeat
