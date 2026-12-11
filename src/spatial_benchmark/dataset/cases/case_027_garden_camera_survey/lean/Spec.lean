import SpatialProofs

namespace GardenSurvey

structure Band where
  lo : Int
  hi : Int
  deriving DecidableEq

def Band.Holds (b : Band) (u : Int) : Prop := b.lo ≤ u ∧ u ≤ b.hi

instance (b : Band) (u : Int) : Decidable (b.Holds u) := by
  unfold Band.Holds
  infer_instance

def Band.end (b : Band) (upper : Bool) : Int := if upper then b.hi else b.lo

structure Point where
  x : Int
  y : Int
  deriving DecidableEq

structure PointBands where
  x : Band
  y : Band

structure GapBands where
  left : Band
  right : Band

structure World where
  rimX : Band
  rimY : Band
  mounts : Fin 4 → Point
  openings : Fin 2 → Band
  near : Int
  far : Int

structure Observed where
  rimX : Bool → Band
  rimY : Bool → Band
  mounts : Fin 4 → PointBands
  openings : Fin 2 → GapBands
  face : Band

-- When targetY is beyond the trellis and cameraY is behind it, the
-- crossing-minus-jamb has a strictly positive denominator targetY - cameraY.
def difference (cameraX cameraY targetX targetY crossY jamb : Int) : Int :=
  (cameraX - jamb) * (targetY - crossY) + (targetX - jamb) * (crossY - cameraY)

def within (w : World) (a : Fin 4) (g : Fin 2)
    (xi yi : Bool) (crossY : Int) : Prop :=
  let c := w.mounts a
  let gap := w.openings g
  0 < difference c.x c.y (w.rimX.end xi) (w.rimY.end yi) crossY gap.lo ∧
  difference c.x c.y (w.rimX.end xi) (w.rimY.end yi) crossY gap.hi < 0

instance (w : World) (a : Fin 4) (g : Fin 2) (xi yi : Bool) (s : Int) :
    Decidable (within w a g xi yi s) := by
  unfold within
  infer_instance

def clearAt (w : World) (a : Fin 4) (g : Fin 2) (crossY : Int) : Prop :=
  ∀ xi yi : Bool, within w a g xi yi crossY

instance (w : World) (a : Fin 4) (g : Fin 2) (s : Int) :
    Decidable (clearAt w a g s) :=
  inferInstanceAs (Decidable (∀ _ _ : Bool, _))

def sees (w : World) (a : Fin 4) : Prop :=
  (clearAt w a 0 w.near ∧ clearAt w a 0 w.far) ∨
  (clearAt w a 1 w.near ∧ clearAt w a 1 w.far)

instance (w : World) (a : Fin 4) : Decidable (sees w a) := by
  unfold sees
  infer_instance

def ValidWorld (w : World) : Prop :=
  w.near ≤ 0 ∧ 0 ≤ w.far ∧ w.near < w.far ∧
  w.rimX.lo < w.rimX.hi ∧ w.rimY.lo < w.rimY.hi ∧
  (∀ a : Fin 4, (w.mounts a).y < w.near) ∧ w.far < w.rimY.lo ∧
  (w.openings 0).lo < (w.openings 0).hi ∧
  (w.openings 0).hi < (w.openings 1).lo ∧ (w.openings 1).lo < (w.openings 1).hi

instance (w : World) : Decidable (ValidWorld w) := by
  unfold ValidWorld
  infer_instance

def Admissible (w : World) (e : Observed) : Prop :=
  ValidWorld w ∧ e.face.Holds w.near ∧ e.face.Holds w.far ∧
  (∀ b : Bool, (e.rimX b).Holds (w.rimX.end b) ∧ (e.rimY b).Holds (w.rimY.end b)) ∧
  (∀ a : Fin 4, (e.mounts a).x.Holds (w.mounts a).x ∧ (e.mounts a).y.Holds (w.mounts a).y) ∧
  (∀ g : Fin 2, (e.openings g).left.Holds (w.openings g).lo ∧
    (e.openings g).right.Holds (w.openings g).hi)

instance (w : World) (e : Observed) : Decidable (Admissible w e) := by
  unfold Admissible
  infer_instance

def CornerSign (cx cy px py f jamb : Band) (orientation : Int) : Prop :=
  ∀ i j k l m n : Bool,
    0 < orientation * difference (cx.end i) (cy.end j) (px.end k) (py.end l) (f.end m) (jamb.end n)

instance (cx cy px py f jamb : Band) (o : Int) :
    Decidable (CornerSign cx cy px py f jamb o) :=
  inferInstanceAs (Decidable (∀ _ _ _ _ _ _ : Bool, _))

def SourceFits (e : Observed) (a : Fin 4) (g : Fin 2) : Prop :=
  let c := e.mounts a
  let gap := e.openings g
  ∀ xi yi : Bool,
    CornerSign c.x c.y (e.rimX xi) (e.rimY yi) e.face gap.left 1 ∧
    CornerSign c.x c.y (e.rimX xi) (e.rimY yi) e.face gap.right (-1)

instance (e : Observed) (a : Fin 4) (g : Fin 2) : Decidable (SourceFits e a g) := by
  unfold SourceFits
  infer_instance

def BlocksBy (e : Observed) (a : Fin 4) (g : Fin 2) (xi yi right : Bool) : Prop :=
  let c := e.mounts a
  let gap := e.openings g
  CornerSign c.x c.y (e.rimX xi) (e.rimY yi) ⟨0, 0⟩
    (if right then gap.right else gap.left) (if right then 1 else -1)

instance (e : Observed) (a : Fin 4) (g : Fin 2) (xi yi right : Bool) :
    Decidable (BlocksBy e a g xi yi right) := by
  unfold BlocksBy
  infer_instance

end GardenSurvey
