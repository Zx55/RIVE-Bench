import SpatialProofs
import Lean

namespace Ravine

structure Band where
  lo : Int
  hi : Int
  deriving Repr

def Band.contains (b : Band) (u x : Int) : Prop :=
  b.lo * u ≤ x ∧ x ≤ b.hi * u

instance (b : Band) (u x : Int) : Decidable (b.contains u x) := by
  unfold Band.contains
  infer_instance

def Band.add (a b : Band) : Band := ⟨a.lo + b.lo, a.hi + b.hi⟩
def Band.sub (a b : Band) : Band := ⟨a.lo - b.hi, a.hi - b.lo⟩

def Band.mul (a b : Band) : Band :=
  ⟨min (min (a.lo * b.lo) (a.lo * b.hi)) (min (a.hi * b.lo) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.lo * b.hi)) (max (a.hi * b.lo) (a.hi * b.hi))⟩

structure Point where
  x : Int
  y : Int
  z : Int
  deriving DecidableEq

structure PointBand where
  x : Band
  y : Band
  z : Band

def PointBand.contains (b : PointBand) (s : Int) (p : Point) : Prop :=
  b.x.contains s p.x ∧ b.y.contains s p.y ∧ b.z.contains s p.z

instance (b : PointBand) (s : Int) (p : Point) : Decidable (b.contains s p) := by
  unfold PointBand.contains
  infer_instance

structure Plane where
  riseX : Int
  riseY : Int
  intercept : Int
  deriving DecidableEq

structure PlaneBand where
  riseX : Band
  riseY : Band
  intercept : Band

def PlaneBand.contains (b : PlaneBand) (s : Int) (p : Plane) : Prop :=
  b.riseX.contains s p.riseX ∧ b.riseY.contains s p.riseY ∧ b.intercept.contains s p.intercept

instance (b : PlaneBand) (s : Int) (p : Plane) : Decidable (b.contains s p) := by
  unfold PlaneBand.contains
  infer_instance

structure Pair where
  left : Point
  right : Point
  deriving DecidableEq

structure PairBand where
  left : PointBand
  right : PointBand

structure Site where
  scale : Int
  lower : Plane
  upper : Plane
  selectUpper : Bool
  probes : Fin 4 → Pair

structure Source where
  lower : PlaneBand
  upper : PlaneBand
  selectUpper : Bool
  probes : Fin 4 → PairBand

def Site.selected (w : Site) : Plane :=
  if w.selectUpper then w.upper else w.lower

def Source.selected (b : Source) : PlaneBand :=
  if b.selectUpper then b.upper else b.lower

def Site.fits (w : Site) (b : Source) : Prop :=
  0 < w.scale ∧ w.selectUpper = b.selectUpper ∧
  b.lower.contains w.scale w.lower ∧ b.upper.contains w.scale w.upper ∧
  ∀ i, (b.probes i).left.contains w.scale (w.probes i).left ∧
       (b.probes i).right.contains w.scale (w.probes i).right

instance (w : Site) (b : Source) : Decidable (w.fits b) := by
  unfold Site.fits
  infer_instance

-- The common positive denominator is 1000 * scale².
def heightAt (w : Site) (p : Point) : Int :=
  (p.z-w.selected.intercept)*(1000*w.scale) - w.selected.riseX*p.x - w.selected.riseY*p.y

def heightBand (b : Source) (p : PointBand) : Band :=
  Band.sub
    (Band.sub ((p.z.sub b.selected.intercept).mul ⟨1000,1000⟩)
      (b.selected.riseX.mul p.x))
    (b.selected.riseY.mul p.y)

-- The positive weights are an interior point of the open marker segment.
def Crossing (w : Site) (i : Fin 4) : Prop :=
  ∃ a b : Int, 0 < a ∧ 0 < b ∧
    a * heightAt w (w.probes i).left + b * heightAt w (w.probes i).right = 0

def Retains (missing : Nat) (w v : Site) : Prop :=
  w.scale=v.scale ∧
  (missing≠1 → w.lower.riseX=v.lower.riseX ∧ w.upper.riseX=v.upper.riseX ∧
                w.lower.intercept=v.lower.intercept ∧ w.upper.intercept=v.upper.intercept) ∧
  (missing≠2 → w.lower.riseY=v.lower.riseY ∧ w.upper.riseY=v.upper.riseY ∧
                w.lower.intercept=v.lower.intercept ∧ w.upper.intercept=v.upper.intercept) ∧
  (missing≠3 → w.selectUpper=v.selectUpper) ∧
  (missing≠4 → w.probes 0=v.probes 0 ∧ w.probes 1=v.probes 1) ∧
  (missing≠5 → w.probes 2=v.probes 2 ∧ w.probes 3=v.probes 3)

instance (n : Nat) (w v : Site) : Decidable (Retains n w v) := by
  unfold Retains
  infer_instance

end Ravine
