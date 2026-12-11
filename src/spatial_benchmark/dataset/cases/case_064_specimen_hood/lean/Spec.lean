import SpatialProofs

namespace SpecimenHood

open SpatialProofs (Interval)

structure Levels (α : Type) where
  lower : α
  upper : α
  lowRoof : α
  highRoof : α
  deriving DecidableEq

structure Circle where
  x : Int
  y : Int
  radius : Int
  elevated : Bool

structure RimEvidence where
  left : Interval
  right : Interval
  elevated : Bool
  deriving DecidableEq

structure KeyFit where
  pinWidth : Int
  holeWidth : Int
  pinLength : Int
  holeLength : Int
  pinTop : Int
  holeDepth : Int
  spareWidth : Int

structure World where
  den : Int
  reverse : Bool
  width : Int
  length : Int
  step : Int
  skirt : Int
  z : Levels Int
  discs : Fin 4 → Circle
  key : KeyFit

structure Evidence where
  reverse : Bool
  step : Interval
  skirt : Interval
  z : Levels Interval
  rims : Fin 4 → RimEvidence

def inBand (p : Interval) (d n : Int) : Prop :=
  p.lo*d ≤ n ∧ n ≤ p.hi*d

instance (p : Interval) (d n : Int) : Decidable (inBand p d n) := by
  unfold inBand
  infer_instance

def admissibleHeight (e : Levels Interval) (d : Int) (w : Levels Int) : Prop :=
  inBand e.lower d w.lower ∧ inBand e.upper d w.upper ∧
  inBand e.lowRoof d w.lowRoof ∧ inBand e.highRoof d w.highRoof

instance (e : Levels Interval) (d : Int) (w : Levels Int) :
    Decidable (admissibleHeight e d w) := by
  unfold admissibleHeight
  infer_instance

def RimEvidence.holds (e : RimEvidence) (d : Int) (b : Circle) : Prop :=
  inBand e.left d (b.x-b.radius) ∧ inBand e.right d (b.x+b.radius) ∧
  b.elevated = e.elevated

instance (e : RimEvidence) (d : Int) (b : Circle) : Decidable (e.holds d b) := by
  unfold RimEvidence.holds
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧ w.reverse = e.reverse ∧ w.width = 93000*w.den ∧
  inBand e.step w.den w.step ∧ inBand e.skirt w.den w.skirt ∧
  admissibleHeight e.z w.den w.z ∧ ∀ i, (e.rims i).holds w.den (w.discs i)

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

def Physical (w : World) : Prop :=
  0 < w.den ∧ w.width = 93000*w.den ∧ w.length = 58000*w.den ∧
  0 < w.skirt ∧ w.skirt < w.step ∧ w.step < w.width-w.skirt ∧
  0 < w.z.lower ∧ w.z.lower < w.z.lowRoof ∧ w.z.lowRoof < w.z.upper ∧
  w.z.upper < w.z.highRoof ∧
  (∀ i, let d := w.discs i
    0 < d.radius ∧ 0 < d.y-d.radius ∧ d.y+d.radius < w.length) ∧
  0 < w.key.pinWidth ∧ w.key.pinWidth < w.key.holeWidth ∧
  0 < w.key.pinLength ∧ w.key.pinLength < w.key.holeLength ∧
  0 < w.key.pinTop ∧ w.key.pinTop < w.key.holeDepth ∧ w.key.holeWidth < w.key.spareWidth

instance (w : World) : Decidable (Physical w) := by
  unfold Physical
  infer_instance

def top (w : World) (i : Fin 4) : Int :=
  if (w.discs i).elevated then w.z.upper else w.z.lower

def topBand (e : Evidence) (i : Fin 4) : Interval :=
  if (e.rims i).elevated then e.z.upper else e.z.lower

def lowRegion (w : World) (x : Int) : Prop :=
  if w.reverse then w.width-w.step ≤ x else x ≤ w.step

def avoidsLowRoof (w : World) (i : Fin 4) : Prop :=
  let d := w.discs i
  if w.reverse then d.x+d.radius < w.width-w.step else w.step < d.x-d.radius

instance (w : World) (i : Fin 4) : Decidable (avoidsLowRoof w i) := by
  unfold avoidsLowRoof
  infer_instance

def Safe (w : World) (i : Fin 4) : Prop :=
  let d := w.discs i
  w.skirt < d.x-d.radius ∧ d.x+d.radius < w.width-w.skirt ∧
  top w i < w.z.highRoof ∧ (top w i < w.z.lowRoof ∨ avoidsLowRoof w i)

instance (w : World) (i : Fin 4) : Decidable (Safe w i) := by
  unfold Safe
  infer_instance

def missLowGuard (e : Evidence) (i : Fin 4) : Prop :=
  if e.reverse then (e.rims i).right.hi < 93000-e.step.hi else e.step.hi < (e.rims i).left.lo

instance (e : Evidence) (i : Fin 4) : Decidable (missLowGuard e i) := by
  unfold missLowGuard
  infer_instance

def entersLowGuard (e : Evidence) (i : Fin 4) : Prop :=
  if e.reverse then 93000-e.step.lo < (e.rims i).right.lo else (e.rims i).left.hi < e.step.lo

instance (e : Evidence) (i : Fin 4) : Decidable (entersLowGuard e i) := by
  unfold entersLowGuard
  infer_instance

def passGuard (e : Evidence) (i : Fin 4) : Prop :=
  e.skirt.hi < (e.rims i).left.lo ∧ (e.rims i).right.hi < 93000-e.skirt.hi ∧
  (topBand e i).hi < e.z.highRoof.lo ∧
  ((topBand e i).hi < e.z.lowRoof.lo ∨ missLowGuard e i)

instance (e : Evidence) (i : Fin 4) : Decidable (passGuard e i) := by
  unfold passGuard
  infer_instance

def blockGuard (e : Evidence) (i : Fin 4) : Prop :=
  e.z.lowRoof.hi < (topBand e i).lo ∧ entersLowGuard e i

instance (e : Evidence) (i : Fin 4) : Decidable (blockGuard e i) := by
  unfold blockGuard
  infer_instance

def sq (a : Int) : Int := a*a

def onDisc (d : Circle) (x y : Int) : Prop := sq (x-d.x) + sq (y-d.y) ≤ sq d.radius

def heldRoles (missing : Nat) (a b : Evidence) : Prop :=
  (missing ≠ 1 → a.rims 0 = b.rims 0 ∧ a.rims 2 = b.rims 2) ∧
  (missing ≠ 2 → a.rims 1 = b.rims 1 ∧ a.rims 3 = b.rims 3) ∧
  (missing ≠ 3 → a.step = b.step ∧ a.skirt = b.skirt ∧ a.z = b.z) ∧
  (missing ≠ 4 → a.reverse = b.reverse)

instance (missing : Nat) (a b : Evidence) : Decidable (heldRoles missing a b) := by
  unfold heldRoles
  infer_instance

end SpecimenHood
