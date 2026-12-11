import SpatialProofs

namespace TerraceRoll

abbrev Site := Fin 4

-- Distances are normalized micrometres. Bearings are microdegrees.
structure Motion (α : Type) where
  radial : α
  paint : α
  beforeReturn : α
  afterStart : α
  wholeDiskLate : α
  verticalAway : α

structure Measurements where
  smallRim : Int
  largeRim : Int
  shoulderSpan : Int
  direction : Bool
  patch : Site → Int × Int × Int

structure Observation where
  source : Measurements
  radialBand : Site → Int × Int
  paintBand : Site → Int × Int
  angularAndVerticalLower : Site → Int × Int × Int × Int

structure World where
  scale : Int
  signs : Site → Motion Int
  nearest : Site → Int

def Bound (b : Int × Int) (s x : Int) : Prop :=
  s * b.1 ≤ x ∧ x ≤ s * b.2

-- This geometry contract follows from the actual continuous finite arc.
-- It states radial and vertical lower bounds, equality at the center ray
-- when that ray lies on the arc, and the whole-disc angular exclusion.
def ArcLaws (w : World) : Prop :=
  ∀ k, let q := w.signs k
    q.radial ≤ w.nearest k ∧ -(q.radial) ≤ w.nearest k ∧
    q.verticalAway ≤ w.nearest k ∧
    (q.beforeReturn > 0 → q.afterStart > 0 →
        w.nearest k = max q.radial (-q.radial)) ∧
    (q.wholeDiskLate > 0 → q.paint ≤ w.nearest k)

def LocalAdmits (e : Observation) (w : World) (k : Site) : Prop :=
  let q := w.signs k
  let a := e.angularAndVerticalLower k
  Bound (e.radialBand k) w.scale q.radial ∧
  Bound (e.paintBand k) w.scale q.paint ∧
  w.scale*a.1 ≤ q.beforeReturn ∧ w.scale*a.2.1 ≤ q.afterStart ∧
  w.scale*a.2.2.1 ≤ q.wholeDiskLate ∧ w.scale*a.2.2.2 ≤ q.verticalAway

def Admits (e : Observation) (w : World) : Prop :=
  0 < w.scale ∧ ArcLaws w ∧ ∀ k, LocalAdmits e w k

def answer (w : World) (k : Site) : Prop :=
  w.nearest k < (w.signs k).paint

def Positive (e : Observation) (k : Site) : Prop :=
  (e.radialBand k).2 < (e.paintBand k).1 ∧
  -(e.radialBand k).1 < (e.paintBand k).1 ∧
  0 < (e.angularAndVerticalLower k).1 ∧
  0 < (e.angularAndVerticalLower k).2.1

def Rejected (e : Observation) (k : Site) : Prop :=
  (e.paintBand k).2 ≤ (e.radialBand k).1 ∨
  (e.paintBand k).2 ≤ -(e.radialBand k).2 ∨
  0 < (e.angularAndVerticalLower k).2.2.1 ∨
  (e.paintBand k).2 ≤ (e.angularAndVerticalLower k).2.2.2

def SameRemaining (omittedRole : Fin 5) (e f : Observation) : Prop :=
  (omittedRole ≠ 0 → e.source.smallRim = f.source.smallRim) ∧
  (omittedRole ≠ 1 → e.source.largeRim = f.source.largeRim) ∧
  (omittedRole ≠ 2 → e.source.shoulderSpan = f.source.shoulderSpan) ∧
  (omittedRole ≠ 3 → e.source.direction = f.source.direction) ∧
  (omittedRole ≠ 4 → e.source.patch = f.source.patch)

end TerraceRoll
