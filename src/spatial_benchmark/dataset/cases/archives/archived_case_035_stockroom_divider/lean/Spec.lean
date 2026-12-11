import SpatialProofs

namespace Stockroom

structure Shelf where
  installedOffset : Bool
  offsetSquare : Bool
  centerSquare : Bool
  span : Nat
  divider : Nat
  offsetLeft : Nat
  centerLeft : Nat
  carton : Nat

def liveSquare (w : Shelf) : Bool :=
  if w.installedOffset then w.offsetSquare else w.centerSquare

def leftWidth (w : Shelf) : Nat :=
  if w.installedOffset then w.offsetLeft else w.centerLeft

def rightWidth (w : Shelf) : Nat := w.span - w.divider - leftWidth w

def capacity (w : Shelf) : Nat := leftWidth w / w.carton + rightWidth w / w.carton

def FitsRow (w : Shelf) (left right : Nat) : Prop :=
  left*w.carton ≤ leftWidth w ∧ right*w.carton ≤ rightWidth w

def AnswerQty : Fin 4 → Nat
  | 0 => 4
  | 1 => 5
  | 2 => 3
  | 3 => 6

def CountIs (w : Shelf) (i : Fin 4) : Prop := capacity w = AnswerQty i

def Seen (engagedSquare : Bool) (w : Shelf) : Prop :=
  liveSquare w = engagedSquare ∧ w.offsetSquare = true ∧ w.centerSquare = false ∧
  (2150 ≤ w.span ∧ w.span ≤ 2170) ∧
  (38 ≤ w.divider ∧ w.divider ≤ 42) ∧
  (892 ≤ w.offsetLeft ∧ w.offsetLeft ≤ 924) ∧
  (1048 ≤ w.centerLeft ∧ w.centerLeft ≤ 1072) ∧
  (324 ≤ w.carton ∧ w.carton ≤ 342)

end Stockroom
