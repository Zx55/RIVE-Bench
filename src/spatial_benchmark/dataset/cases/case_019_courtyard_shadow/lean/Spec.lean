import SpatialProofs
import Lean

namespace Courtyard

structure Band where
  lo : Int
  hi : Int

def Band.Holds (b : Band) (x : Int) : Prop := b.lo ≤ x ∧ x ≤ b.hi

def Band.end (b : Band) (upper : Bool) : Int := if upper then b.hi else b.lo

instance (b : Band) (x : Int) : Decidable (b.Holds x) := inferInstanceAs (Decidable (_ ∧ _))

structure XY where
  x : Int
  y : Int

structure World where
  target : XY
  displacement : XY
  shadow : XY
  height : Int
  south : Int
  north : Int
  anchorY : Int
  anchorX : Fin 4 → Int
  plates : Fin 2 → Band

-- Coordinates in millimetres. A world allows a one millimetre residual in the
-- horizontal inverse projection so the source intervals include rounding.
def inverseResidual (target landing displacement height : Int) : Int :=
  1000 * (landing - target) - height * displacement

def SunProjection (w : World) : Prop :=
  (Band.mk (-1000) 1000).Holds (inverseResidual w.target.x w.shadow.x w.displacement.x w.height) ∧
  (Band.mk (-1000) 1000).Holds (inverseResidual w.target.y w.shadow.y w.displacement.y w.height)

instance (w : World) : Decidable (SunProjection w) := inferInstanceAs (Decidable (_ ∧ _))

-- Multiply the signed x distance from the given plate edge by the positive
-- anchor-to-ring y separation. The intersection at each y is unique.
def difference (tx ty ax ay y edge : Int) : Int :=
  (tx - edge) * (ay - y) + (ax - edge) * (y - ty)

def CoveredAt (w : World) (anchor : Fin 4) (y : Int) (plate : Fin 2) : Prop :=
  0 < difference w.target.x w.target.y (w.anchorX anchor) w.anchorY y (w.plates plate).lo ∧
  difference w.target.x w.target.y (w.anchorX anchor) w.anchorY y (w.plates plate).hi < 0

instance (w : World) (a : Fin 4) (y : Int) (p : Fin 2) : Decidable (CoveredAt w a y p) :=
  inferInstanceAs (Decidable (_ ∧ _))

def option (w : World) (anchor : Fin 4) : Prop :=
  w.target.y < w.south ∧ w.south < w.north ∧ w.north < w.anchorY ∧
  ((CoveredAt w anchor w.south 0 ∧ CoveredAt w anchor w.north 0) ∨
   (CoveredAt w anchor w.south 1 ∧ CoveredAt w anchor w.north 1))

instance (w : World) (a : Fin 4) : Decidable (option w a) := inferInstanceAs (Decidable (_ ∧ _))

structure Observations where
  castX : Band
  castY : Band
  driftX : Band
  driftY : Band
  height : Band
  south : Band
  north : Band
  anchorY : Band
  anchorX : Fin 4 → Band
  lowEdge : Fin 2 → Band
  highEdge : Fin 2 → Band

def Fits (w : World) (o : Observations) : Prop :=
  SunProjection w ∧ o.castX.Holds w.shadow.x ∧ o.castY.Holds w.shadow.y ∧
  o.driftX.Holds w.displacement.x ∧ o.driftY.Holds w.displacement.y ∧ o.height.Holds w.height ∧
  o.south.Holds w.south ∧ o.north.Holds w.north ∧ o.anchorY.Holds w.anchorY ∧
  (∀ a, (o.anchorX a).Holds (w.anchorX a)) ∧
  (∀ p, (o.lowEdge p).Holds (w.plates p).lo) ∧ (∀ p, (o.highEdge p).Holds (w.plates p).hi)

instance (w : World) (o : Observations) : Decidable (Fits w o) := inferInstanceAs (Decidable (_ ∧ _))

def Along (w : World) : Prop := w.target.y < w.south ∧ w.south < w.north ∧ w.north < w.anchorY

def CornerTransfer (shadow height slope output : Band) : Prop :=
  ∀ i j k : Bool, output.Holds (1000 * shadow.end i - height.end j * slope.end k)

instance (s h d o : Band) : Decidable (CornerTransfer s h d o) :=
  inferInstanceAs (Decidable (∀ _ : Bool, _))

def CornerSign (tx ty ax ay y edge : Band) (orientation : Int) : Prop :=
  ∀ i j k l m n : Bool,
    0 < orientation * difference (tx.end i) (ty.end j) (ax.end k) (ay.end l) (y.end m) (edge.end n)

instance (tx ty ax ay y edge : Band) (o : Int) : Decidable (CornerSign tx ty ax ay y edge o) :=
  inferInstanceAs (Decidable (∀ _ : Bool, _))

end Courtyard
