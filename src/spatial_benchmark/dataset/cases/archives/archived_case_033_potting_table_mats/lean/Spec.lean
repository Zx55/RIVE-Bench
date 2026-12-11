import SpatialProofs

namespace PottingTableMats

open SpatialProofs

abbrev Option := Fin 4

structure Mat (α : Type) where
  x : α
  y : α
  radius : α

structure Tray (α : Type) where
  left : α
  right : α
  bottom : α
  top : α

structure Scene (α : Type) where
  leftMat : Mat α
  rightMat : Mat α
  tray : Option → Tray α

abbrev World := Scene Int
abbrev Observation := Scene Interval

def sq (x : Int) : Int := x * x

def Inside (m : Mat Int) (x y : Int) : Prop :=
  0 < m.radius ∧ sq (x - m.x) + sq (y - m.y) < sq m.radius

instance (m : Mat Int) (x y : Int) : Decidable (Inside m x y) := by
  unfold Inside
  infer_instance

def RectFits (m : Mat Int) (t : Tray Int) : Prop :=
  Inside m t.left t.bottom ∧ Inside m t.right t.bottom ∧
  Inside m t.left t.top ∧ Inside m t.right t.top

instance (m : Mat Int) (t : Tray Int) : Decidable (RectFits m t) := by
  unfold RectFits
  infer_instance

def Fits (w : World) (k : Option) : Prop :=
  RectFits w.leftMat (w.tray k) ∧ RectFits w.rightMat (w.tray k)

instance (w : World) (k : Option) : Decidable (Fits w k) := by
  unfold Fits
  infer_instance

def MatSeen (b : Mat Interval) (m : Mat Int) : Prop :=
  b.x.Contains m.x ∧ b.y.Contains m.y ∧ b.radius.Contains m.radius

def TraysSeen (e : Observation) (w : World) : Prop :=
  ∀ k, (e.tray k).left.Contains (w.tray k).left ∧ (e.tray k).right.Contains (w.tray k).right ∧
  (e.tray k).bottom.Contains (w.tray k).bottom ∧ (e.tray k).top.Contains (w.tray k).top

def Admits (e : Observation) (w : World) : Prop :=
  MatSeen e.leftMat w.leftMat ∧ MatSeen e.rightMat w.rightMat ∧ TraysSeen e w

def far (x c : Interval) : Int := max (c.hi - x.lo) (x.hi - c.lo)

def near (x c : Interval) : Int := max 0 (max (x.lo - c.hi) (c.lo - x.hi))

def across (a b : Interval) : Interval := ⟨min a.lo b.lo, max a.hi b.hi⟩

def FitsBand (m : Mat Interval) (t : Tray Interval) : Prop :=
  0 < m.radius.lo ∧
  sq (far (across t.left t.right) m.x) + sq (far (across t.bottom t.top) m.y) < sq m.radius.lo

instance (m : Mat Interval) (t : Tray Interval) : Decidable (FitsBand m t) := by
  unfold FitsBand
  infer_instance

def xEdge (t : Tray α) (upper : Bool) : α := if upper then t.right else t.left

def yEdge (t : Tray α) (upper : Bool) : α := if upper then t.top else t.bottom

def MissesBand (m : Mat Interval) (t : Tray Interval) (ux uy : Bool) : Prop :=
  0 ≤ m.radius.hi ∧
  sq m.radius.hi < sq (near (xEdge t ux) m.x) + sq (near (yEdge t uy) m.y)

instance (m : Mat Interval) (t : Tray Interval) (ux uy : Bool) : Decidable (MissesBand m t ux uy) := by
  unfold MissesBand
  infer_instance

end PottingTableMats
