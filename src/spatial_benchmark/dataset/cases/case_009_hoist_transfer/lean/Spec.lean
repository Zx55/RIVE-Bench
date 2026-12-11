import SpatialProofs

namespace Hoist

open SpatialProofs (Interval)

structure Vec where
  x : Int
  y : Int
  deriving DecidableEq, BEq, Repr

def sub (a b : Vec) : Vec := ⟨a.x - b.x, a.y - b.y⟩
def dot (a b : Vec) : Int := a.x * b.x + a.y * b.y
def squared (a : Vec) : Int := dot a a
def det (a b : Vec) : Int := a.x * b.y - a.y * b.x

inductive Mark where
  | p1 | p2 | p3 | start | stop | a | b | c | d
  deriving DecidableEq, BEq, Repr

def marks : List Mark := [.p1, .p2, .p3, .start, .stop, .a, .b, .c, .d]

def viewOf : Mark → Nat
  | .p1 => 1
  | .p2 => 2
  | .p3 => 3
  | .start | .stop => 4
  | .a | .b => 5
  | .c | .d => 6

structure World where
  pivot : Vec
  point : Mark → Vec

def Survey (w : World) : Prop :=
  squared (sub (w.point .p3) w.pivot) = squared (sub (w.point .p2) w.pivot) ∧
  squared (sub (w.point .p1) w.pivot) = squared (sub (w.point .p2) w.pivot)

instance (w : World) : Decidable (Survey w) := by unfold Survey; infer_instance

/-- The smaller counterclockwise turn is the intersection of two half-planes. -/
def MinorSweep (w : World) : Prop :=
  0 < det (sub (w.point .start) w.pivot) (sub (w.point .stop) w.pivot)

instance (w : World) : Decidable (MinorSweep w) := by unfold MinorSweep; infer_instance

/-- Floor projection of the hook when azimuth and trolley travel are independent. -/
def option (w : World) (m : Mark) : Prop :=
  squared (sub (w.point m) w.pivot) ≤ squared (sub (w.point .p2) w.pivot) ∧
  0 ≤ det (sub (w.point .start) w.pivot) (sub (w.point m) w.pivot) ∧
  0 ≤ det (sub (w.point m) w.pivot) (sub (w.point .stop) w.pivot)

instance (w : World) (m : Mark) : Decidable (option w m) := by unfold option; infer_instance

def agreesExcept (omitted : Nat) (base alt : World) : Bool :=
  marks.all (fun m => viewOf m == omitted || base.point m == alt.point m)

structure Box where
  x : Interval
  y : Interval
  deriving Repr

def Box.Contains (b : Box) (v : Vec) : Prop := b.x.Contains v.x ∧ b.y.Contains v.y

instance (b : Box) (v : Vec) : Decidable (b.Contains v) := by
  unfold Box.Contains Interval.Contains
  infer_instance

def HitsBands (bounds : Mark → Box) (w : World) : Prop :=
  ∀ m, (bounds m).Contains (w.point m)

def Admissible (bounds : Mark → Box) (w : World) : Prop :=
  Survey w ∧ HitsBands bounds w

end Hoist
