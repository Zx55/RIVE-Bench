import SpatialProofs

namespace CrossingRail

open SpatialProofs

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure Motion where
  firstX : Int
  firstY : Int
  secondX : Int
  secondY : Int
  deriving DecidableEq

structure Panel where
  west : Int
  east : Int
  south : Int
  north : Int
  deriving DecidableEq

structure World where
  marks : Motion
  floor : Mark → Panel

def sq (a : Int) : Int := a*a

def speedX (m : Motion) : Int := m.firstX-m.secondX

def speedY (m : Motion) : Int := m.firstY-m.secondY

def timeNum (m : Motion) : Int := m.firstX*speedX m + m.firstY*speedY m

def timeDen (m : Motion) : Int := sq (speedX m) + sq (speedY m)

def nearestX (m : Motion) : Int := timeNum m*speedX m - m.firstX*timeDen m

def nearestY (m : Motion) : Int := timeNum m*speedY m - m.firstY*timeDen m

def onRemaining (m : Motion) : Prop :=
  0 < timeDen m ∧ timeDen m < timeNum m ∧
    nearestX m < 3450*timeDen m ∧ nearestY m < 3800*timeDen m

def includes (p : Panel) (m : Motion) : Prop :=
  let scale := timeDen m + timeDen m
  p.west*scale < nearestX m ∧ nearestX m < p.east*scale ∧
    p.south*scale < nearestY m ∧ nearestY m < p.north*scale

def outcome (w : World) (choice : Mark) : Prop :=
  onRemaining w.marks ∧ includes (w.floor choice) w.marks

instance (w : World) (choice : Mark) : Decidable (outcome w choice) := by
  unfold outcome onRemaining includes
  infer_instance

def addI (a b : Interval) : Interval :=
  ⟨a.lo+b.lo, a.hi+b.hi⟩

def subI (a b : Interval) : Interval :=
  ⟨a.lo-b.hi, a.hi-b.lo⟩

def mulI (a b : Interval) : Interval :=
  ⟨a.lo*b.lo, a.hi*b.hi⟩

structure Evidence where
  x₀ : Interval
  y₀ : Interval
  x₁ : Interval
  y₁ : Interval
  floor : Mark → Panel

def ux (e : Evidence) : Interval := subI e.x₀ e.x₁

def uy (e : Evidence) : Interval := subI e.y₀ e.y₁

def pRange (e : Evidence) : Interval := addI (mulI e.x₀ (ux e)) (mulI e.y₀ (uy e))

def dRange (e : Evidence) : Interval := addI (mulI (ux e) (ux e)) (mulI (uy e) (uy e))

def xRange (e : Evidence) : Interval := subI (mulI (pRange e) (ux e)) (mulI e.x₀ (dRange e))

def yRange (e : Evidence) : Interval := subI (mulI (pRange e) (uy e)) (mulI e.y₀ (dRange e))

def panelNear (a b : Panel) : Prop :=
  (⟨b.west-12, b.west+12⟩ : Interval).Contains a.west ∧
  (⟨b.east-12, b.east+12⟩ : Interval).Contains a.east ∧
  (⟨b.south-12, b.south+12⟩ : Interval).Contains a.south ∧
  (⟨b.north-12, b.north+12⟩ : Interval).Contains a.north

def Admits (e : Evidence) (w : World) : Prop :=
  e.x₀.Contains w.marks.firstX ∧ e.y₀.Contains w.marks.firstY ∧
  e.x₁.Contains w.marks.secondX ∧ e.y₁.Contains w.marks.secondY ∧
  0 ≤ e.x₀.lo ∧ 0 ≤ e.y₀.lo ∧ 0 ≤ (ux e).lo ∧ 0 ≤ (uy e).lo ∧
  ∀ choice, panelNear (w.floor choice) (e.floor choice)

def safeTime (e : Evidence) : Prop :=
  0 < (dRange e).lo ∧ (dRange e).hi < (pRange e).lo ∧
    (xRange e).hi < 3450*(dRange e).lo ∧ (yRange e).hi < 3800*(dRange e).lo

instance (e : Evidence) : Decidable (safeTime e) := by
  unfold safeTime
  infer_instance

def markedInside (e : Evidence) (choice : Mark) : Prop :=
  let span := addI (dRange e) (dRange e)
  let p := e.floor choice
  axisMaximum (p.west+12) span < (xRange e).lo ∧
  axisMaximum (-(p.east-12)) span < -(xRange e).hi ∧
  axisMaximum (p.south+12) span < (yRange e).lo ∧
  axisMaximum (-(p.north-12)) span < -(yRange e).hi

instance (e : Evidence) (choice : Mark) : Decidable (markedInside e choice) := by
  unfold markedInside
  infer_instance

def disjointX (a b : Panel) : Prop :=
  a.east+24 ≤ b.west ∨ b.east+24 ≤ a.west

instance (a b : Panel) : Decidable (disjointX a b) := by
  unfold disjointX
  infer_instance

end CrossingRail
