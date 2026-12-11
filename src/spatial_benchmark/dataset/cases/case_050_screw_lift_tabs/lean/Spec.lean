import SpatialProofs

namespace ScrewLift

open SpatialProofs (Interval)

def InBand (s : Interval) (d n : Int) : Prop :=
  s.lo * d ≤ n ∧ n ≤ s.hi * d

instance (s : Interval) (d n : Int) : Decidable (InBand s d n) := by
  unfold InBand
  infer_instance

def addI (a b : Interval) : Interval := ⟨a.lo + b.lo, a.hi + b.hi⟩

def subI (a b : Interval) : Interval := ⟨a.lo - b.hi, a.hi - b.lo⟩

def scaleI (n : Int) (a : Interval) : Interval := ⟨n * a.lo, n * a.hi⟩

def mulI (a b : Interval) : Interval :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

structure Tab where
  clockwiseAngle : Int
  halfSpan : Int
  inner : Int
  outer : Int
  bottom : Int
  top : Int

structure TabBand where
  directedAngle : Interval
  halfSpan : Interval
  inner : Interval
  outer : Interval
  bottom : Interval
  top : Interval

/-- All lengths are in mm, azimuths in degrees, and numerators
    have a common positive denominator. -/
structure World where
  den : Int
  pitch : Int
  starts : Int
  clockwise : Bool
  radius : Int
  swing : Int
  tabs : Fin 4 → Tab

structure Evidence where
  pitch : Interval
  starts : Int
  clockwise : Bool
  radius : Interval
  swing : Interval
  tabs : Fin 4 → TabBand

def World.center (w : World) (i : Fin 4) : Int :=
  if w.clockwise then (w.tabs i).clockwiseAngle else -(w.tabs i).clockwiseAngle

def TabBand.Holds (t : TabBand) (w : World) (i : Fin 4) : Prop :=
  InBand t.directedAngle w.den (w.center i) ∧
  InBand t.halfSpan w.den (w.tabs i).halfSpan ∧
  InBand t.inner w.den (w.tabs i).inner ∧
  InBand t.outer w.den (w.tabs i).outer ∧
  InBand t.bottom w.den (w.tabs i).bottom ∧
  InBand t.top w.den (w.tabs i).top

instance (t : TabBand) (w : World) (i : Fin 4) : Decidable (t.Holds w i) := by
  unfold TabBand.Holds
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.den ∧ e.starts = w.starts ∧ 0 ≤ w.starts ∧
  e.clockwise = w.clockwise ∧ InBand e.pitch w.den w.pitch ∧
  InBand e.radius w.den w.radius ∧ InBand e.swing w.den w.swing ∧
  ∀ i, (e.tabs i).Holds w i

instance (e : Evidence) (w : World) : Decidable (Admits e w) := by
  unfold Admits
  infer_instance

def Physical (w : World) : Prop :=
  0 < w.den ∧ 0 < w.pitch ∧ 0 < w.starts ∧ 0 < w.radius ∧
  w.radius < w.swing ∧
  (∀ i, -(180 * w.den) ≤ w.center i ∧ w.center i ≤ 180 * w.den ∧
    0 < (w.tabs i).halfSpan ∧ (w.tabs i).halfSpan ≤ 15 * w.den ∧
    0 < (w.tabs i).inner ∧ (w.tabs i).inner < (w.tabs i).outer ∧
    (w.tabs i).bottom < (w.tabs i).top)

instance (w : World) : Decidable (Physical w) := by
  unfold Physical
  infer_instance

def stroke (w : World) (t : Int) : Prop := 0 ≤ t ∧ t ≤ 180 * w.den

def heightNum (w : World) (t : Int) : Int := (w.starts * w.pitch) * t

def heightOK (w : World) (i : Fin 4) (t : Int) : Prop :=
  (360 * ((w.tabs i).bottom - w.radius)) * w.den ≤ heightNum w t ∧
  heightNum w t ≤ (360 * ((w.tabs i).top + w.radius)) * w.den

/-- A witness at the central azimuth meets the physical vertical face:
    the radial ray is interior and the height gap is no greater than the sphere radius. -/
def midpointHit (w : World) (i : Fin 4) : Prop :=
  stroke w (w.center i) ∧
  (w.tabs i).inner < w.swing ∧ w.swing < (w.tabs i).outer ∧
  heightOK w i (w.center i)

instance (w : World) (i : Fin 4) : Decidable (midpointHit w i) := by
  unfold midpointHit stroke heightOK
  infer_instance

/-- Expand by two degrees, a conservative angular envelope for the measured
    sphere-to-radius ratios. The three adjacent copies cover the finite stroke.
    This is a necessary envelope for physical contact, including boundary touch. -/
def angular (w : World) (i : Fin 4) (t shift : Int) : Prop :=
  w.center i + shift * w.den - ((w.tabs i).halfSpan + 2 * w.den) ≤ t ∧
  t ≤ w.center i + shift * w.den + ((w.tabs i).halfSpan + 2 * w.den)

def World.refine (w : World) (q : Int) : World where
  den := w.den * q
  pitch := w.pitch * q
  starts := w.starts
  clockwise := w.clockwise
  radius := w.radius * q
  swing := w.swing * q
  tabs := fun i =>
    let t := w.tabs i
    ⟨t.clockwiseAngle * q, t.halfSpan * q, t.inner * q, t.outer * q,
     t.bottom * q, t.top * q⟩

/-- Allow a one-mm vertical cushion in the necessary envelope. Together with
    the strict slack in angular expansion it permits rational witnesses
    even for an isolated real-valued tangency. Stroke endpoints are rational. -/
def heightPossible (w : World) (i : Fin 4) (t : Int) : Prop :=
  (360 * ((w.tabs i).bottom - w.radius - w.den)) * w.den ≤ heightNum w t ∧
  heightNum w t ≤ (360 * ((w.tabs i).top + w.radius + w.den)) * w.den

def possibleHit (w : World) (i : Fin 4) : Prop :=
  ∃ q : Int, 0 < q ∧ ∃ t : Int,
    let grid := w.refine q
    stroke grid t ∧
    (angular grid i t (-360) ∨ angular grid i t 0 ∨ angular grid i t 360) ∧
    heightPossible grid i t

/-- Sound contact interpretation between a sufficient point witness and the
    whole-sweep necessary envelope. Proofs hold for every such interpretation,
    including the actual ball and sector after the physical geometry audit. -/
def ModelsContact (w : World) (contact : Fin 4 → Prop) : Prop :=
  (∀ i, midpointHit w i → contact i) ∧ (∀ i, contact i → possibleHit w i)

def lowerHeight (e : Evidence) (i : Fin 4) : Interval :=
  scaleI 360 (subI (e.tabs i).bottom e.radius)

def upperHeight (e : Evidence) (i : Fin 4) : Interval :=
  scaleI 360 (addI (e.tabs i).top e.radius)

def possibleLower (e : Evidence) (i : Fin 4) : Interval :=
  subI (lowerHeight e i) ⟨360, 360⟩

def possibleUpper (e : Evidence) (i : Fin 4) : Interval :=
  addI (upperHeight e i) ⟨360, 360⟩

def heightRange (e : Evidence) (t : Interval) : Interval :=
  mulI (scaleI e.starts e.pitch) t

def turnRange (e : Evidence) (i : Fin 4) (shift : Int) : Interval :=
  let b := (e.tabs i).directedAngle
  let p := (e.tabs i).halfSpan
  ⟨b.lo + shift - (p.hi + 2), b.hi + shift + (p.hi + 2)⟩

def guardedIn (e : Evidence) (i : Fin 4) : Prop :=
  let tabB := e.tabs i
  0 ≤ tabB.directedAngle.lo ∧ tabB.directedAngle.hi ≤ 180 ∧
  tabB.inner.hi < e.swing.lo ∧ e.swing.hi < tabB.outer.lo ∧
  (lowerHeight e i).hi ≤ (heightRange e tabB.directedAngle).lo ∧
  (heightRange e tabB.directedAngle).hi ≤ (upperHeight e i).lo

instance (e : Evidence) (i : Fin 4) : Decidable (guardedIn e i) := by
  unfold guardedIn
  infer_instance

def excludes (e : Evidence) (i : Fin 4) (shift : Int) : Prop :=
  let t := turnRange e i shift
  180 < t.lo ∨ t.hi < 0 ∨ (heightRange e t).hi < (possibleLower e i).lo ∨
  (possibleUpper e i).hi < (heightRange e t).lo

def guardedOut (e : Evidence) (i : Fin 4) : Prop :=
  excludes e i (-360) ∧ excludes e i 0 ∧ excludes e i 360

instance (e : Evidence) (i : Fin 4) : Decidable (guardedOut e i) := by
  unfold guardedOut excludes
  infer_instance

def samePlan (a b : Evidence) (i : Fin 4) : Prop :=
  let x := a.tabs i
  let y := b.tabs i
  x.directedAngle = y.directedAngle ∧ x.halfSpan = y.halfSpan ∧
  x.inner = y.inner ∧ x.outer = y.outer

def sameElevation (a b : Evidence) (i : Fin 4) : Prop :=
  (a.tabs i).bottom = (b.tabs i).bottom ∧ (a.tabs i).top = (b.tabs i).top

instance (a b : Evidence) (i : Fin 4) : Decidable (samePlan a b i) := by
  unfold samePlan
  infer_instance

instance (a b : Evidence) (i : Fin 4) : Decidable (sameElevation a b i) := by
  unfold sameElevation
  infer_instance

/-- Camera-indexed blocks of held derived evidence. Radius is stable in all
    alternatives and was measured independently by both elevation surveys. -/
def heldRoles (skip : Nat) (a b : Evidence) : Prop :=
  a.radius = b.radius ∧
  (skip ≠ 1 → a.pitch = b.pitch) ∧
  (skip ≠ 2 → a.starts = b.starts) ∧
  (skip ≠ 3 → a.clockwise = b.clockwise ∧ a.swing = b.swing ∧ ∀ i, samePlan a b i) ∧
  (skip ≠ 4 → sameElevation a b 0 ∧ sameElevation a b 1) ∧
  (skip ≠ 5 → sameElevation a b 2 ∧ sameElevation a b 3)

instance (skip : Nat) (a b : Evidence) : Decidable (heldRoles skip a b) := by
  unfold heldRoles
  infer_instance

end ScrewLift
