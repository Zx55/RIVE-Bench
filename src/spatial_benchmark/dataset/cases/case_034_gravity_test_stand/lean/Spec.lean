import SpatialProofs

namespace GravityStand

inductive Cup where
  | a | b | c | d
deriving DecidableEq

structure Receivers where
  nearLeft : Cup
  nearRight : Cup
  farLeft : Cup
  farRight : Cup
deriving DecidableEq

def Receivers.at (r : Receivers) (far right : Bool) : Cup :=
  match far, right with
  | false, false => r.nearLeft
  | false, true => r.nearRight
  | true, false => r.farLeft
  | true, true => r.farRight

/-- Local sleeve coordinates and longitudinal endpoints, in millimetres.
    The visible docking collar allows the two transverse poses being compared. -/
structure World where
  localU : Int
  localV : Int
  handleFar : Bool
  leftZ : Int
  rightZ : Int
  receivers : Receivers

def transportY (w : World) : Int := if w.handleFar then w.localU else -w.localU

def transportX (w : World) : Int := if w.handleFar then -w.localV else w.localV

def chosenFar (w : World) : Bool := decide (0 < transportY w)

def chosenRight (w : World) : Bool := decide (w.rightZ < w.leftZ)

def winner (w : World) : Cup := w.receivers.at (chosenFar w) (chosenRight w)

def option (w : World) (candidate : Cup) : Prop := winner w = candidate

instance (w : World) (candidate : Cup) : Decidable (option w candidate) :=
  inferInstanceAs (Decidable (winner w = candidate))

/-- Multiply the physical affine height at x by twice the deck half-length. -/
def heightNumerator (w : World) (halfLength x : Int) : Int :=
  (halfLength - x) * w.leftZ + (halfLength + x) * w.rightZ

structure Guide where
  halfLength : Int
  halfWidth : Int
  dividerHalfWidth : Int
  outerWallInset : Int
  releaseSlack : Int
  ballRadius : Int
  mouthInnerX : Int
  mouthOuterX : Int
  mouthInnerY : Int
  mouthOuterY : Int
  mouthZ : Int
  neckRadius : Int
  tipRadius : Int
  cupMouthHalfSize : Int
  tipZ : Int
  cupRimZ : Int
  labelInsetFromAxis : Int

def mag (q : Int) : Int := if q < 0 then -q else q

def guideClearance (g : Guide) (w : World) : Prop :=
  let swept : Int := g.releaseSlack + g.ballRadius
  let y := mag (transportY w)
  let lower := if chosenRight w then w.rightZ else w.leftZ
  0 < g.halfLength ∧
  mag (transportX w) + swept < g.halfLength ∧
  g.dividerHalfWidth + swept < y ∧
  y + swept < g.halfWidth - g.outerWallInset ∧
  g.mouthInnerX + g.ballRadius < g.halfLength ∧
  g.halfLength + g.ballRadius < g.mouthOuterX ∧
  g.mouthInnerY + swept < y ∧
  y + swept < g.mouthOuterY ∧
  g.mouthZ < lower ∧
  g.ballRadius < g.neckRadius ∧
  g.neckRadius < g.tipRadius ∧
  g.tipRadius < g.cupMouthHalfSize ∧
  g.tipRadius < g.labelInsetFromAxis ∧
  g.cupRimZ < g.tipZ

instance (g : Guide) (w : World) : Decidable (guideClearance g w) := by
  unfold guideClearance
  infer_instance

/-- The four observations contribute separate signed relations or a visible bijection. -/
structure Evidence where
  towardHandle : Bool
  handleFar : Bool
  lowRight : Bool
  receivers : Receivers

def Admissible (e : Evidence) (w : World) : Prop :=
  w.localU ≠ 0 ∧
  decide (0 < w.localU) = e.towardHandle ∧
  w.handleFar = e.handleFar ∧
  w.leftZ ≠ w.rightZ ∧
  chosenRight w = e.lowRight ∧
  w.receivers = e.receivers

instance (e : Evidence) (w : World) : Decidable (Admissible e w) := by
  unfold Admissible
  infer_instance

def sourceWinner (e : Evidence) : Cup :=
  e.receivers.at (e.towardHandle == e.handleFar) e.lowRight

end GravityStand
