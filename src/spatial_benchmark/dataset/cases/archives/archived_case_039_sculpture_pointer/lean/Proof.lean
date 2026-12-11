import Spec

namespace SculpturePointer

open SpatialProofs

theorem boundedProduct {a b : Interval} {x y : Int} (hx : a.Contains x) (hy : b.Contains y) :
    x*y ≤ productUpper a b := by
  have cut := axisUpper (n := y) hx
  unfold axisMaximum at cut
  rw [Int.mul_comm y x] at cut
  unfold productUpper
  split at cut
  · rw [Int.mul_comm y a.hi] at cut
    exact Int.le_trans cut (Int.le_trans (axisUpper (n := a.hi) hy) (Int.le_max_right ..))
  · rw [Int.mul_comm y a.lo] at cut
    exact Int.le_trans cut (Int.le_trans (axisUpper (n := a.lo) hy) (Int.le_max_left ..))

theorem boundedDot {a b : ArrowBox} {x y : Arrow} (hx : inBox a x) (hy : inBox b y) :
    dot x y ≤ upperDot a b :=
  Int.add_le_add (boundedProduct hx.1 hy.1) (boundedProduct hx.2 hy.2)

theorem negativeDot {a b : ArrowBox} {x y : Arrow} (hx : inBox a x) (hy : inBox b y) :
    -dot x y ≤ upperDot a (reversed b) := by
  have h : inBox (reversed b) ⟨-y.x,-y.y⟩ :=
    ⟨Interval.negContained hy.1, Interval.negContained hy.2⟩
  have bounds := boundedDot hx h
  unfold dot at bounds ⊢
  dsimp only at bounds
  simp only [Int.mul_neg] at bounds
  omega

theorem isObtuse (e : Evidence) (w : World) (m : Mark) (h : Admits e w)
    (negative : markedObtuse e m) : obtuse w m :=
  Int.lt_of_le_of_lt (boundedDot h.1 (h.2 m)) negative

theorem isAcute (e : Evidence) (w : World) (m : Mark) (h : Admits e w)
    (positive : markedAcute e m) : ¬ obtuse w m := by
  intro wrong
  have hbound := negativeDot h.1 (h.2 m)
  unfold markedAcute at positive
  unfold obtuse at wrong
  omega

end SculpturePointer
