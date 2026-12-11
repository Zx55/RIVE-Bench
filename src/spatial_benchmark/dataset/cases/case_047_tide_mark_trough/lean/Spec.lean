import SpatialProofs

namespace TideTrough

open SpatialProofs (Interval)

/-- The common positive denominator allows arbitrary rational coordinates.
    World lengths use millimetres and slopes use thousandths. -/
def InBand (s : Interval) (d n : Int) : Prop :=
  s.lo * d ≤ n ∧ n ≤ s.hi * d

instance (s : Interval) (d n : Int) : Decidable (InBand s d n) := by
  unfold InBand
  infer_instance

def addI (a b : Interval) : Interval := ⟨a.lo + b.lo, a.hi + b.hi⟩
def scaleI (a : Interval) : Interval := ⟨1000 * a.lo, 1000 * a.hi⟩
def mulI (a b : Interval) : Interval :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

structure Eye where
  x : Int
  y : Int
  z : Int

structure EyeBand where
  x : Interval
  y : Interval
  z : Interval

def EyeBand.Holds (p : EyeBand) (den : Int) (eye : Eye) : Prop :=
  InBand p.x den eye.x ∧ InBand p.y den eye.y ∧ InBand p.z den eye.z

instance (p : EyeBand) (d : Int) (eye : Eye) : Decidable (p.Holds d eye) := by
  unfold EyeBand.Holds
  infer_instance

structure Patch where
  left : Int
  bottom : Int
  right : Int
  top : Int

structure PatchBand where
  left : Interval
  bottom : Interval
  right : Interval
  top : Interval

def PatchBand.Holds (r : PatchBand) (den : Int) (patch : Patch) : Prop :=
  InBand r.left den patch.left ∧ InBand r.bottom den patch.bottom ∧
  InBand r.right den patch.right ∧ InBand r.top den patch.top

instance (r : PatchBand) (d : Int) (patch : Patch) : Decidable (r.Holds d patch) := by
  unfold PatchBand.Holds
  infer_instance

structure World where
  den : Int
  intercept : Int
  slopeX : Int
  slopeY : Int
  eyes : Fin 4 → Eye
  patches : Fin 4 → Patch

/-- Water depth expressed in 1/1000 mm at a fixed horizontal point. -/
def depth (w : World) (x y : Int) : Int :=
  1000 * w.intercept + w.slopeX * x + w.slopeY * y

def columnFits (w : World) (x y : Int) : Prop :=
  0 < depth w x y ∧ depth w x y < 1080000 * w.den

instance (w : World) (x y : Int) : Decidable (columnFits w x y) := by
  unfold columnFits
  infer_instance

def wetCorners (w : World) : Prop :=
  columnFits w (-800) (-800) ∧ columnFits w (-800) 800 ∧
  columnFits w 800 (-800) ∧ columnFits w 800 800

instance (w : World) : Decidable (wetCorners w) := by
  unfold wetCorners
  infer_instance

structure Evidence where
  slopeX : Interval
  slopeY : Interval
  frontLo : Interval
  frontHi : Interval
  sideLo : Interval
  sideHi : Interval
  eyes : Fin 4 → EyeBand
  patches : Fin 4 → PatchBand

def admitsTraces (e : Evidence) (w : World) : Prop :=
  InBand (scaleI e.frontLo) w.den (depth w (-640) (-800)) ∧
  InBand (scaleI e.frontHi) w.den (depth w 640 (-800)) ∧
  InBand (scaleI e.sideLo) w.den (depth w 800 (-640)) ∧
  InBand (scaleI e.sideHi) w.den (depth w 800 640)

instance (e : Evidence) (w : World) : Decidable (admitsTraces e w) := by
  unfold admitsTraces
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧ wetCorners w ∧ admitsTraces e w ∧
  InBand e.slopeX w.den w.slopeX ∧ InBand e.slopeY w.den w.slopeY ∧
  ∀ i, (e.eyes i).Holds w.den (w.eyes i) ∧ (e.patches i).Holds w.den (w.patches i)

/-- Old gravity has direction (slopeX, slopeY, -1) in the vat frame.
    These numerators represent its floor intersection at scale 1000 * den². -/
def floorX (w : World) (i : Fin 4) : Int :=
  (1000 * (w.eyes i).x) * w.den + w.slopeX * (w.eyes i).z

def floorY (w : World) (i : Fin 4) : Int :=
  (1000 * (w.eyes i).y) * w.den + w.slopeY * (w.eyes i).z

def scaledEdge (w : World) (numerator : Int) : Int := (1000 * numerator) * w.den

def answer (w : World) (i : Fin 4) : Prop :=
  scaledEdge w (w.patches i).left < floorX w i ∧
  scaledEdge w (w.patches i).bottom < floorY w i ∧
  floorX w i < scaledEdge w (w.patches i).right ∧
  floorY w i < scaledEdge w (w.patches i).top

instance (w : World) (i : Fin 4) : Decidable (answer w i) := by
  unfold answer
  infer_instance

def reach (pos slope height : Interval) : Interval := addI (scaleI pos) (mulI slope height)
def reachX (e : Evidence) (i : Fin 4) : Interval := reach (e.eyes i).x e.slopeX (e.eyes i).z
def reachY (e : Evidence) (i : Fin 4) : Interval := reach (e.eyes i).y e.slopeY (e.eyes i).z

def guardedIn (e : Evidence) (i : Fin 4) : Prop :=
  (scaleI (e.patches i).left).hi < (reachX e i).lo ∧
  (scaleI (e.patches i).bottom).hi < (reachY e i).lo ∧
  (reachX e i).hi < (scaleI (e.patches i).right).lo ∧
  (reachY e i).hi < (scaleI (e.patches i).top).lo

instance (e : Evidence) (i : Fin 4) : Decidable (guardedIn e i) := by
  unfold guardedIn
  infer_instance

def guardedOut (e : Evidence) (i : Fin 4) : Prop :=
  (reachX e i).hi ≤ (scaleI (e.patches i).left).lo ∨
  (reachY e i).hi ≤ (scaleI (e.patches i).bottom).lo ∨
  (scaleI (e.patches i).right).hi ≤ (reachX e i).lo ∨
  (scaleI (e.patches i).top).hi ≤ (reachY e i).lo

instance (e : Evidence) (i : Fin 4) : Decidable (guardedOut e i) := by
  unfold guardedOut
  infer_instance

end TideTrough
