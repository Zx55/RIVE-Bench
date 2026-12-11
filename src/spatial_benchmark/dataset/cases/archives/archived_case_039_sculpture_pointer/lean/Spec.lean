import SpatialProofs

namespace SculpturePointer

open SpatialProofs

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure Arrow where
  x : Int
  y : Int
  deriving DecidableEq

structure World where
  pointer : Arrow
  spokes : Mark → Arrow

def dot (a b : Arrow) : Int := a.x*b.x+a.y*b.y

def obtuse (w : World) (m : Mark) : Prop := dot w.pointer (w.spokes m) < 0

instance (w : World) (m : Mark) : Decidable (obtuse w m) := by
  unfold obtuse
  infer_instance

structure ArrowBox where
  x : Interval
  y : Interval

def inBox (box : ArrowBox) (direction : Arrow) : Prop :=
  box.x.Contains direction.x ∧ box.y.Contains direction.y

instance (box : ArrowBox) (direction : Arrow) : Decidable (inBox box direction) := by
  unfold inBox Interval.Contains
  infer_instance

structure Evidence where
  pointer : ArrowBox
  spokes : Mark → ArrowBox

def Admits (e : Evidence) (w : World) : Prop :=
  inBox e.pointer w.pointer ∧ ∀ m, inBox (e.spokes m) (w.spokes m)

def productUpper (a b : Interval) : Int :=
  max (axisMaximum a.lo b) (axisMaximum a.hi b)

def upperDot (a b : ArrowBox) : Int :=
  productUpper a.x b.x + productUpper a.y b.y

def reversed (a : ArrowBox) : ArrowBox :=
  ⟨a.x.reversed, a.y.reversed⟩

def markedObtuse (e : Evidence) (m : Mark) : Prop :=
  upperDot e.pointer (e.spokes m) < 0

def markedAcute (e : Evidence) (m : Mark) : Prop :=
  upperDot e.pointer (reversed (e.spokes m)) < 0

instance (e : Evidence) (m : Mark) : Decidable (markedObtuse e m) := by
  unfold markedObtuse
  infer_instance

instance (e : Evidence) (m : Mark) : Decidable (markedAcute e m) := by
  unfold markedAcute
  infer_instance

end SculpturePointer
