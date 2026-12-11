import SpatialProofs

namespace PrismCradle

open SpatialProofs (Interval)

inductive Port
  | nw | ne | sw | se
  deriving DecidableEq, Repr

inductive Phase
  | amber | teal
  deriving DecidableEq, Repr

structure Pt where
  x : Int
  y : Int
  deriving DecidableEq, Repr

structure Box where
  x : Interval
  y : Interval
  deriving DecidableEq, Repr

/-- Arbitrarily fine rational coordinates use a shared positive unit denominator. -/
def InBand (b : Interval) (den n : Int) : Prop :=
  b.lo * den ≤ n ∧ n ≤ b.hi * den

def Box.Holds (b : Box) (d : Int) (p : Pt) : Prop :=
  InBand b.x d p.x ∧ InBand b.y d p.y

instance (b : Interval) (d n : Int) : Decidable (InBand b d n) := by
  unfold InBand
  infer_instance

instance (b : Box) (d : Int) (p : Pt) : Decidable (b.Holds d p) := by
  unfold Box.Holds
  infer_instance

def intAdd (a b : Interval) : Interval := ⟨a.lo + b.lo, a.hi + b.hi⟩
def intSub (a b : Interval) : Interval := ⟨a.lo - b.hi, a.hi - b.lo⟩
def intMul (a b : Interval) : Interval :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

def sumPoint (p q : Pt) : Pt := ⟨p.x + q.x, p.y + q.y⟩

structure OpticalRead where
  input : Port → Box
  deviation : Port → Box
  measuredSpot : Box

def allowed (view : OpticalRead) (port : Port) : Bool :=
  !((intAdd (view.input port).x (view.deviation port).x).disjoint view.measuredSpot.x) &&
  !((intAdd (view.input port).y (view.deviation port).y).disjoint view.measuredSpot.y)

structure Triangle where
  first : Pt
  second : Pt
  third : Pt
  deriving DecidableEq, Repr

structure TriangleBands where
  first : Box
  second : Box
  third : Box
  deriving DecidableEq, Repr

def TriangleBands.Holds (b : TriangleBands) (d : Int) (t : Triangle) : Prop :=
  b.first.Holds d t.first ∧ b.second.Holds d t.second ∧ b.third.Holds d t.third

instance (b : TriangleBands) (d : Int) (t : Triangle) : Decidable (b.Holds d t) := by
  unfold TriangleBands.Holds
  infer_instance

def orient (a b p : Pt) : Int :=
  (b.x - a.x) * (p.y - a.y) - (b.y - a.y) * (p.x - a.x)

def oneOrientBand (a b p : Box) : Interval :=
  intSub
    (intMul (intSub b.x a.x) (intSub p.y a.y))
    (intMul (intSub b.y a.y) (intSub p.x a.x))

def meet (a b : Interval) : Interval := ⟨max a.lo b.lo, min a.hi b.hi⟩

def orientBand (a b p : Box) : Interval :=
  meet (oneOrientBand a b p) (meet (oneOrientBand b p a) (oneOrientBand p a b))

/-- Triangles are stored with the three photographed feet in counterclockwise order. -/
def containsStrict (t : Triangle) (p : Pt) : Prop :=
  0 < orient t.first t.second t.third ∧
    0 < orient t.first t.second p ∧
    0 < orient t.second t.third p ∧
    0 < orient t.third t.first p

instance (t : Triangle) (p : Pt) : Decidable (containsStrict t p) := by
  unfold containsStrict
  infer_instance

def guardInside (t : TriangleBands) (p : Box) : Prop :=
  0 < (orientBand t.first t.second t.third).lo ∧
    0 < (orientBand t.first t.second p).lo ∧
    0 < (orientBand t.second t.third p).lo ∧
    0 < (orientBand t.third t.first p).lo

instance (t : TriangleBands) (p : Box) : Decidable (guardInside t p) := by
  unfold guardInside
  infer_instance

def guardOutside (t : TriangleBands) (p : Box) : Prop :=
  (orientBand t.first t.second p).hi ≤ 0 ∨
    (orientBand t.second t.third p).hi ≤ 0 ∨
    (orientBand t.third t.first p).hi ≤ 0

instance (t : TriangleBands) (p : Box) : Decidable (guardOutside t p) := by
  unfold guardOutside
  infer_instance

structure Clearance where
  offset : Int
  collar : Int
  bore : Int

structure ClearanceBands where
  offset : Interval
  collar : Interval
  bore : Interval

def ClearanceBands.holds (b : ClearanceBands) (d : Int) (c : Clearance) : Prop :=
  InBand b.offset d c.offset ∧ InBand b.collar d c.collar ∧ InBand b.bore d c.bore

instance (b : ClearanceBands) (d : Int) (c : Clearance) : Decidable (b.holds d c) := by
  unfold ClearanceBands.holds
  infer_instance

def Clearance.fits (c : Clearance) : Prop :=
  c.offset + c.collar < c.bore ∧ -c.offset + c.collar < c.bore

instance (c : Clearance) : Decidable c.fits := by
  unfold Clearance.fits
  infer_instance

def ClearanceBands.safe (b : ClearanceBands) : Prop :=
  b.offset.hi + b.collar.hi < b.bore.lo ∧ -b.offset.lo + b.collar.hi < b.bore.lo

def ClearanceBands.clips (b : ClearanceBands) : Prop :=
  b.bore.hi ≤ b.offset.lo + b.collar.lo ∨ b.bore.hi ≤ -b.offset.hi + b.collar.lo

instance (b : ClearanceBands) : Decidable b.safe := by
  unfold ClearanceBands.safe
  infer_instance
instance (b : ClearanceBands) : Decidable b.clips := by
  unfold ClearanceBands.clips
  infer_instance

structure World where
  denominator : Int
  active : Port
  centers : Port → Pt
  deviations : Phase → Port → Pt
  triangles : Fin 4 → Triangle
  clearance : Fin 4 → Clearance

structure Evidence where
  optics : Phase → OpticalRead
  cradleCenters : Fin 4 → Port → Box
  triangles : Fin 4 → TriangleBands
  clearance : Fin 4 → ClearanceBands

def phaseObservation (e : Evidence) (w : World) (p : Phase) : Prop :=
  let o := e.optics p
  (o.input w.active).Holds w.denominator (w.centers w.active) ∧
    (o.deviation w.active).Holds w.denominator (w.deviations p w.active) ∧
    o.measuredSpot.Holds w.denominator (sumPoint (w.centers w.active) (w.deviations p w.active))

instance (e : Evidence) (w : World) (p : Phase) :
    Decidable (phaseObservation e w p) := by
  unfold phaseObservation
  infer_instance

def Admits (e : Evidence) (w : World) : Prop :=
  0 < w.denominator ∧ phaseObservation e w .amber ∧ phaseObservation e w .teal ∧
  ∀ i : Fin 4,
    (e.cradleCenters i w.active).Holds w.denominator (w.centers w.active) ∧
    (e.triangles i).Holds w.denominator (w.triangles i)

def answer (w : World) (i : Fin 4) : Prop :=
  containsStrict (w.triangles i) (w.centers w.active)

instance (w : World) (i : Fin 4) : Decidable (answer w i) := by
  unfold answer
  infer_instance

def FitAdmits (e : Evidence) (w : World) : Prop :=
  Admits e w ∧ ∀ i, (e.clearance i).holds w.denominator (w.clearance i)

def chosen (w : World) (i : Fin 4) : Prop := answer w i ∧ (w.clearance i).fits

instance (w : World) (i : Fin 4) : Decidable (chosen w i) := by
  unfold chosen
  infer_instance

end PrismCradle
