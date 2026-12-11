import SpatialProofs

namespace LightingLab

open SpatialProofs (Interval)

inductive Route where
  | a | b | c | d
  deriving DecidableEq

abbrev north : Route → Bool
  | .a | .b => true
  | .c | .d => false

structure Tray where
  left : Int
  right : Int
  rear : Int

structure World where
  x : Int
  y : Int
  radiusMicrons : Int
  mirror : Int
  lamp : Int
  tray : Route → Tray

abbrev lateral (w : World) (p : Route) : Int := if north p then w.x else w.y
abbrev longitudinal (w : World) (p : Route) : Int := if north p then w.y else w.x

abbrev Eligible (w : World) (p : Route) : Prop :=
  (w.tray p).left < lateral w p ∧ lateral w p < (w.tray p).right ∧
    (w.tray p).rear < longitudinal w p

abbrev CanRoll (w : World) (p : Route) : Prop :=
  ∃ travel : Int, 0 ≤ travel ∧ (w.tray p).left < lateral w p ∧
    lateral w p < (w.tray p).right ∧
      (w.tray p).rear + travel < longitudinal w p ∧
      longitudinal w p < (w.tray p).rear + travel + 800

-- Physical y span and projected radius use the unchanged first-surface bearing.
abbrev virtualDistance (w : World) : Int := 2 * w.mirror - w.x + 4000

abbrev SameReflection (w : World) : Prop :=
  0 < virtualDistance w ∧ w.y = virtualDistance w ∧
    6000 * w.radiusMicrons = 130000 * virtualDistance w

-- The receiving plane is x=-6000 and its calibrated shadow center is y=8000.
abbrev SameShadow (w : World) : Prop :=
  0 < w.lamp - w.x ∧
    (w.lamp + 6000) * w.y = 8000 * (w.lamp - w.x) ∧
    12000 * (w.lamp + 6000) * w.radiusMicrons = 16000 * 130000 * (w.lamp - w.x)

structure TrayBounds where
  left : Interval
  right : Interval
  rear : Interval

structure Evidence where
  reflection : Interval
  shadow : Interval
  tray : Route → TrayBounds

abbrev TrayConsistent (b : TrayBounds) (t : Tray) : Prop :=
  b.left.Contains t.left ∧ b.right.Contains t.right ∧ b.rear.Contains t.rear

structure Admissible (b : Evidence) (w : World) : Prop where
  reflection : b.reflection.Contains (w.x + w.y)
  shadow : b.shadow.Contains (w.x + 2 * w.y)
  trays : ∀ p, TrayConsistent (b.tray p) (w.tray p)

abbrev xRange (b : Evidence) : Interval :=
  ⟨2 * b.reflection.lo - b.shadow.hi, 2 * b.reflection.hi - b.shadow.lo⟩

abbrev yRange (b : Evidence) : Interval :=
  ⟨b.shadow.lo - b.reflection.hi, b.shadow.hi - b.reflection.lo⟩

abbrev lateralRange (b : Evidence) (p : Route) : Interval :=
  if north p then xRange b else yRange b

abbrev longitudinalRange (b : Evidence) (p : Route) : Interval :=
  if north p then yRange b else xRange b

abbrev Accept (b : Evidence) (p : Route) : Prop :=
  (b.tray p).left.hi < (lateralRange b p).lo ∧
  (lateralRange b p).hi < (b.tray p).right.lo ∧
  (b.tray p).rear.hi < (longitudinalRange b p).lo

abbrev Reject (b : Evidence) (p : Route) : Prop :=
  (lateralRange b p).hi ≤ (b.tray p).left.lo ∨
  (b.tray p).right.hi ≤ (lateralRange b p).lo ∨
  (longitudinalRange b p).hi ≤ (b.tray p).rear.lo

end LightingLab
