import SpatialProofs

open SpatialProofs

namespace ServiceCorridor

structure Position where
  x : Int
  y : Int

structure Rect where
  left : Int
  bottom : Int
  right : Int
  top : Int

structure Route where
  gateWidth : Int
  path : List Position

structure Cart where
  width : Int
  length : Int
  turnRadius : Int
  obstacles : List Rect
  copy : Route
  kitchen : Route

def separates (a b : Rect) : Bool :=
  decide (a.right < b.left ∨ b.right < a.left ∨ a.top < b.bottom ∨ b.top < a.bottom)

def translation (a b : Position) (width length : Int) : Rect :=
  let (hx, hy) := if a.y = b.y then (length / 2, width / 2) else (width / 2, length / 2)
  ⟨min a.x b.x - hx, min a.y b.y - hy, max a.x b.x + hx, max a.y b.y + hy⟩

def turn (p : Position) (r : Int) : Rect :=
  ⟨p.x - r, p.y - r, p.x + r, p.y + r⟩

def pathClear (cart : Cart) : List Position → Bool
  | a :: b :: rest =>
      decide ((a.x = b.x ∨ a.y = b.y) ∧ (a.x ≠ b.x ∨ a.y ≠ b.y)) &&
      cart.obstacles.all (separates (translation a b cart.width cart.length)) &&
      (rest.isEmpty || cart.obstacles.all (separates (turn b cart.turnRadius))) &&
      pathClear cart (b :: rest)
  | [_] => true
  | [] => false

/-- The authored route uses this rectilinear witness. Its gate is compulsory. -/
def passes (cart : Cart) (route : Route) : Bool :=
  decide (0 < cart.width ∧ 0 < cart.length ∧ 0 < cart.turnRadius ∧
    4 * cart.turnRadius * cart.turnRadius ≥ cart.width ^ 2 + cart.length ^ 2 ∧
    cart.width < route.gateWidth) && pathClear cart route.path

structure World where
  yellow : Cart
  blue : Cart

def optionA (w : World) : Prop := passes w.yellow w.yellow.kitchen = true
def optionB (w : World) : Prop := passes w.yellow w.yellow.copy = true
def optionC (w : World) : Prop := passes w.blue w.blue.kitchen = true
def optionD (w : World) : Prop := passes w.blue w.blue.copy = true

instance (w : World) : Decidable (optionA w) := by unfold optionA; infer_instance
instance (w : World) : Decidable (optionB w) := by unfold optionB; infer_instance
instance (w : World) : Decidable (optionC w) := by unfold optionC; infer_instance
instance (w : World) : Decidable (optionD w) := by unfold optionD; infer_instance

end ServiceCorridor
