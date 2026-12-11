import SpatialProofs

open SpatialProofs

namespace PondGrating

def unit : Int := 1000000

def sq (x : Int) : Int := x * x

structure Rectangle where
  left : Int
  right : Int
  near : Int
  far : Int
  deriving DecidableEq
structure RectBand where
  left : Interval
  right : Interval
  near : Interval
  far : Interval

structure World where
  entry : Int
  depth : Int
  cosine : Int
  index : Int
  slope : Int
  floorX : Int
  cross : Int
  slide : Int
  park : Fin 4 → Rectangle

structure Observation where
  entry : Interval
  depth : Interval
  cosine : Interval
  index : Interval
  slope : Interval
  floorX : Interval
  cross : Interval
  slide : Interval
  park : Fin 4 → RectBand

def BandAt (b : Interval) (s x : Int) : Prop := s * b.lo ≤ x ∧ x ≤ s * b.hi

instance (b : Interval) (s x : Int) : Decidable (BandAt b s x) := by
  unfold BandAt
  infer_instance

def Physical (s : Int) (w : World) : Prop :=
  let u := s * unit
  0 ≤ w.slope ∧
    (sq w.cosine + sq w.index - sq u) * sq w.slope = (sq u - sq w.cosine) * sq u ∧
    w.floorX * u = w.entry * u + w.depth * w.slope

instance (s : Int) (w : World) : Decidable (Physical s w) := by
  unfold Physical
  infer_instance

structure Seen (o : Observation) (s : Int) (w : World) : Prop where
  physical : Physical s w
  entry : BandAt o.entry s w.entry
  depth : BandAt o.depth s w.depth
  cosine : BandAt o.cosine s w.cosine
  index : BandAt o.index s w.index
  cross : BandAt o.cross s w.cross
  slide : BandAt o.slide s w.slide
  park : ∀ j : Fin 4,
    BandAt (o.park j).left s (w.park j).left ∧
    BandAt (o.park j).right s (w.park j).right ∧
    BandAt (o.park j).near s (w.park j).near ∧
    BandAt (o.park j).far s (w.park j).far

def Above (w : World) (j : Fin 4) : Prop :=
  (w.park j).left + w.slide < w.floorX ∧ w.floorX < (w.park j).right + w.slide ∧
    (w.park j).near < w.cross ∧ w.cross < (w.park j).far

instance (w : World) (j : Fin 4) : Decidable (Above w j) := by
  unfold Above
  infer_instance

def OpticalCertificate (o : Observation) : Prop :=
  let alo := sq o.cosine.lo + sq o.index.lo - sq unit
  let ahi := sq o.cosine.hi + sq o.index.hi - sq unit
  let blo := sq unit - sq o.cosine.hi
  let bhi := sq unit - sq o.cosine.lo
  0 ≤ o.cosine.lo ∧ 0 ≤ o.index.lo ∧ 0 < alo ∧ 0 ≤ o.slope.lo ∧ 0 ≤ o.slope.hi ∧
    ahi * sq o.slope.lo ≤ blo * sq unit ∧ bhi * sq unit ≤ alo * sq o.slope.hi

instance (o : Observation) : Decidable (OpticalCertificate o) := by
  unfold OpticalCertificate
  infer_instance

def PropagationCertificate (o : Observation) : Prop :=
  0 ≤ o.depth.lo ∧ 0 ≤ o.slope.lo ∧
    o.floorX.lo * unit ≤ o.entry.lo * unit + o.depth.lo * o.slope.lo ∧
    o.entry.hi * unit + o.depth.hi * o.slope.hi ≤ o.floorX.hi * unit

instance (o : Observation) : Decidable (PropagationCertificate o) := by
  unfold PropagationCertificate
  infer_instance

def InsideCertificate (o : Observation) (j : Fin 4) : Prop :=
  (o.park j).left.hi + o.slide.hi < o.floorX.lo ∧
  o.floorX.hi < (o.park j).right.lo + o.slide.lo ∧
  (o.park j).near.hi < o.cross.lo ∧ o.cross.hi < (o.park j).far.lo

instance (o : Observation) (j : Fin 4) : Decidable (InsideCertificate o j) := by
  unfold InsideCertificate
  infer_instance

def SeparateCertificate (o : Observation) (j : Fin 4) : Prop :=
  o.floorX.hi < (o.park j).left.lo + o.slide.lo ∨
  (o.park j).right.hi + o.slide.hi < o.floorX.lo ∨
  o.cross.hi < (o.park j).near.lo ∨
  (o.park j).far.hi < o.cross.lo

instance (o : Observation) (j : Fin 4) : Decidable (SeparateCertificate o j) := by
  unfold SeparateCertificate
  infer_instance

/-- Geometry giving the same retained evidence, independently of perceptual review. -/
def SameExcept (role : Fin 4) (a b : World) : Prop :=
  a.cosine = b.cosine ∧ a.index = b.index ∧
  (role ≠ 0 → a.entry = b.entry ∧ a.cross = b.cross) ∧
  (role ≠ 1 → a.depth = b.depth) ∧
  (role ≠ 2 → a.slide = b.slide) ∧
  (role ≠ 3 → ∀ j, a.park j = b.park j)

instance (role : Fin 4) (a b : World) : Decidable (SameExcept role a b) := by
  unfold SameExcept
  infer_instance

end PondGrating
