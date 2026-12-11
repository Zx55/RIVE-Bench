import SpatialProofs

namespace CompoundLift

structure Shoulder where
  beginX : Int
  endX : Int
  underside : Int

structure World where
  firstSlope : Int
  secondSlope : Int
  firstOnset : Int
  secondOnset : Int
  initial : Int
  stroke : Int
  a : Shoulder
  b : Shoulder
  c : Shoulder
  d : Shoulder

inductive Option where | a | b | c | d

def shoulder (w : World) : Option → Shoulder
  | .a => w.a
  | .b => w.b
  | .c => w.c
  | .d => w.d

def twiceRise (w : World) (t : Int) : Int :=
  2*w.initial + w.firstSlope*max 0 (t-w.firstOnset) +
    w.secondSlope*max 0 (t-w.secondOnset)

def last (w : World) (p : Shoulder) := min w.stroke p.endX
def longitudinalMargin (w : World) (p : Shoulder) := last w p - p.beginX
def heightMargin (w : World) (p : Shoulder) :=
  twiceRise w (last w p) - 2*p.underside

def outcome (w : World) (k : Option) : Prop :=
  let stop := shoulder w k
  0 ≤ longitudinalMargin w stop ∧ 0 ≤ heightMargin w stop

instance (w : World) (k : Option) : Decidable (outcome w k) := by unfold outcome; infer_instance

structure Band where
  lo : Int
  hi : Int

structure StopBounds where
  longitudinal : Band
  height : Band

structure Evidence where
  a : StopBounds
  b : StopBounds
  c : StopBounds
  d : StopBounds

def Reads (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi
instance (b : Band) (x : Int) : Decidable (Reads b x) := by unfold Reads; infer_instance

def AtStop (w : World) (p : Shoulder) (obs : StopBounds) : Prop :=
  Reads obs.longitudinal (longitudinalMargin w p) ∧ Reads obs.height (heightMargin w p)

instance (w : World) (p : Shoulder) (obs : StopBounds) : Decidable (AtStop w p obs) := by
  unfold AtStop
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  AtStop w w.a e.a ∧ AtStop w w.b e.b ∧ AtStop w w.c e.c ∧ AtStop w w.d e.d

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by unfold Admits; infer_instance

end CompoundLift
