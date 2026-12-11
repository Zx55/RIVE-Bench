import SpatialProofs
import Lean

namespace ArcTrolley

structure Band where
  lo : Int
  hi : Int
  deriving Repr

def Band.contains (b : Band) (u x : Int) : Prop :=
  b.lo * u ≤ x ∧ x ≤ b.hi * u

instance (b : Band) (u x : Int) : Decidable (b.contains u x) := by
  unfold Band.contains
  infer_instance

def Band.add (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩
def Band.sub (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def Band.mul (a b : Band) : Band :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

inductive Expr (α : Type) : Nat → Type
  | var : α → Expr α 1
  | const : Int → Expr α 1
  | add : Expr α n → Expr α n → Expr α n
  | sub : Expr α n → Expr α n → Expr α n
  | mul : Expr α n → Expr α m → Expr α (n + m)

def Expr.eval (values : α → Int) (u : Int) : Expr α n → Int
  | .var index => values index
  | .const value => value * u
  | .add a b => a.eval values u + b.eval values u
  | .sub a b => a.eval values u - b.eval values u
  | .mul a b => a.eval values u * b.eval values u

def Expr.bound (bands : α → Band) : Expr α n → Band
  | .var index => bands index
  | .const value => ⟨value, value⟩
  | .add a b => (a.bound bands).add (b.bound bands)
  | .sub a b => (a.bound bands).sub (b.bound bands)
  | .mul a b => (a.bound bands).mul (b.bound bands)

inductive Global where
  | tealSlope | tealOffset | rustSlope | rustOffset | handleX | handleY | stripY
  deriving DecidableEq, Repr

inductive PairCoord where
  | px | py | qx | qy
  deriving DecidableEq, Repr

inductive Local where
  | px | py | qx | qy | cx | cy
  deriving DecidableEq, Repr

structure World where
  scale : Int
  globals : Global → Int
  pair : Fin 4 → PairCoord → Int

structure Source where
  globals : Global → Band
  pair : Fin 4 → PairCoord → Band

/-- Lengths are in millimetres and slopes in thousandths under one positive scale. -/
def World.satisfies (w : World) (b : Source) : Prop :=
  0 < w.scale ∧
  (∀ i, (b.globals i).contains w.scale (w.globals i)) ∧
  (∀ j i, (b.pair j i).contains w.scale (w.pair j i))

def denom : Expr Global 1 := .sub (.var .tealSlope) (.var .rustSlope)

def centerXNum : Expr Global 2 :=
  .mul (.const 1000) (.sub (.var .rustOffset) (.var .tealOffset))

def centerYNum : Expr Global 2 :=
  .sub (.mul (.var .tealSlope) (.var .rustOffset))
       (.mul (.var .rustSlope) (.var .tealOffset))

def southOfHandle : Expr Global 1 := .sub (.var .handleY) (.var .stripY)

def westGuard : Expr Global 2 :=
  .sub centerXNum (.mul (.var .handleX) denom)

def World.d (w : World) : Int := denom.eval w.globals w.scale
def World.cx (w : World) : Int := centerXNum.eval w.globals w.scale
def World.cy (w : World) : Int := centerYNum.eval w.globals w.scale

/-- Homogeneous coordinates of one pin, its corresponding disc, and the turn center. -/
def World.local (w : World) (j : Fin 4) : Local → Int
  | .px => w.pair j .px * w.d
  | .py => w.pair j .py * w.d
  | .qx => w.pair j .qx * w.d
  | .qy => w.pair j .qy * w.d
  | .cx => w.cx
  | .cy => w.cy

/-- Cross product of radius and disc displacement. The scale factor is squared. -/
def approach : Expr Local 2 :=
  .sub (.mul (.sub (.var .px) (.var .cx)) (.sub (.var .qy) (.var .py)))
       (.mul (.sub (.var .py) (.var .cy)) (.sub (.var .qx) (.var .px)))

def World.west (w : World) : Prop := 0 < westGuard.eval w.globals w.scale * w.d

def World.valid (w : World) : Prop :=
  0 < w.scale ∧ w.d ≠ 0 ∧ 0 < southOfHandle.eval w.globals w.scale ∧
  westGuard.eval w.globals w.scale ≠ 0

def World.closes (w : World) (j : Fin 4) : Prop :=
  (w.west ∧ 0 < approach.eval (w.local j) (w.scale * w.d)) ∨
  (¬w.west ∧ approach.eval (w.local j) (w.scale * w.d) < 0)

instance (w : World) : Decidable w.valid := by unfold World.valid; infer_instance
instance (w : World) : Decidable w.west := by unfold World.west; infer_instance
instance (w : World) (j : Fin 4) : Decidable (w.closes j) := by unfold World.closes; infer_instance

def pairDeltaY : Expr PairCoord 1 := .sub (.var .qy) (.var .py)

def World.deltaY (w : World) (j : Fin 4) : Int :=
  pairDeltaY.eval (w.pair j) w.scale

/-- The shortcut takes "down" independently in the two opposed plan crops. -/
def World.imageDown (w : World) (j : Fin 4) : Prop :=
  if j.val < 2 then w.deltaY j < 0 else 0 < w.deltaY j

/-- The shortcut uses a single southward translation in the registered plan. -/
def World.straightSouth (w : World) (j : Fin 4) : Prop := w.deltaY j < 0

instance (w : World) (j : Fin 4) : Decidable (w.imageDown j) := by
  unfold World.imageDown; infer_instance

instance (w : World) (j : Fin 4) : Decidable (w.straightSouth j) := by
  unfold World.straightSouth; infer_instance

def World.spin (w : World) : Int := if w.west then 1 else -1

def World.handleMotionY (w : World) : Int :=
  w.spin * (-(westGuard.eval w.globals w.scale * w.d))

/-- Twice the displacement dot the rigid body's local tangent velocity. -/
def World.gapDerivative (w : World) (j : Fin 4) : Int :=
  let v := w.local j
  let angular := w.spin
  2 * ((v .px - v .qx) * (-angular * (v .py - v .cy)) +
       (v .py - v .qy) * (angular * (v .px - v .cx)))

def sameGlobal (a b : World) (i : Global) : Prop :=
  a.globals i * b.scale = b.globals i * a.scale

def samePair (a b : World) (j : Fin 4) : Prop :=
  a.pair j .px * b.scale = b.pair j .px * a.scale ∧
  a.pair j .py * b.scale = b.pair j .py * a.scale ∧
  a.pair j .qx * b.scale = b.pair j .qx * a.scale ∧
  a.pair j .qy * b.scale = b.pair j .qy * a.scale

instance (a b : World) (i : Global) : Decidable (sameGlobal a b i) := by
  unfold sameGlobal; infer_instance

instance (a b : World) (j : Fin 4) : Decidable (samePair a b j) := by
  unfold samePair; infer_instance

/-- Agreement of the modeled features furnished by every retained photograph. -/
def Retains (omitted : Nat) (a b : World) : Prop :=
  (omitted ≠ 1 → sameGlobal a b .tealSlope ∧ sameGlobal a b .tealOffset) ∧
  (omitted ≠ 2 → samePair a b 0 ∧ samePair a b 1 ∧
    sameGlobal a b .handleX ∧ sameGlobal a b .handleY ∧ sameGlobal a b .stripY) ∧
  (omitted ≠ 3 → sameGlobal a b .rustSlope ∧ sameGlobal a b .rustOffset) ∧
  (omitted ≠ 4 → samePair a b 2 ∧ samePair a b 3)

instance (omitted : Nat) (a b : World) : Decidable (Retains omitted a b) := by
  unfold Retains; infer_instance

end ArcTrolley
