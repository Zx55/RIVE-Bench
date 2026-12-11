import SpatialProofs
import Lean

namespace Headland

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
  deriving DecidableEq

structure PointBand where
  x : Band
  y : Band

def PointBand.contains (b : PointBand) (s : Int) (p : Point) : Prop :=
  b.x.contains s p.x ∧ b.y.contains s p.y

instance (b : PointBand) (s : Int) (p : Point) : Decidable (b.contains s p) := by
  unfold PointBand.contains
  infer_instance

structure Walk where
  start : Point
  bend : Point
  finish : Point
  deriving DecidableEq

structure WalkBand where
  start : PointBand
  bend : PointBand
  finish : PointBand

structure Site where
  scale : Int
  mount : Bool → Bool → Fin 2 → Point
  bellBehind : Bool
  threePins : Bool
  walks : Fin 4 → Walk

structure Source where
  mount : Bool → Bool → Fin 2 → PointBand
  bellBehind : Bool
  threePins : Bool
  walks : Fin 4 → WalkBand

def region (i : Fin 4) : Fin 2 := if i.val < 2 then 0 else 1

def Site.target (w : Site) (k : Fin 2) : Point :=
  w.mount w.bellBehind w.threePins k

def Source.target (s : Source) (k : Fin 2) : PointBand :=
  s.mount s.bellBehind s.threePins k

def Site.fits (w : Site) (s : Source) : Prop :=
  0 < w.scale ∧ w.bellBehind = s.bellBehind ∧ w.threePins = s.threePins ∧
    (∀ side collar k, (s.mount side collar k).contains w.scale (w.mount side collar k)) ∧
    ∀ i, (s.walks i).start.contains w.scale (w.walks i).start ∧
         (s.walks i).bend.contains w.scale (w.walks i).bend ∧
         (s.walks i).finish.contains w.scale (w.walks i).finish

instance (w : Site) (s : Source) : Decidable (w.fits s) := by
  unfold Site.fits
  infer_instance

def terminal (a b t : Point) : Int :=
  (b.x - a.x) * (b.x - t.x) + (b.y - a.y) * (b.y - t.y)

def terminalBand (a b t : PointBand) : Band :=
  ((b.x.sub a.x).mul (b.x.sub t.x)).add ((b.y.sub a.y).mul (b.y.sub t.y))

def lengthSquared (a b : Point) : Int :=
  (b.x - a.x) * (b.x - a.x) + (b.y - a.y) * (b.y - a.y)

def squaredDistanceBand (point target : PointBand) : Band :=
  let dx := point.x.sub target.x
  let dy := point.y.sub target.y
  (dx.mul dx).add (dy.mul dy)

def vertexSquaredRadii (w : Site) (i : Fin 4) : Int × Int × Int :=
  let walk := w.walks i
  let target := w.target (region i)
  ⟨lengthSquared target walk.start, lengthSquared target walk.bend,
    lengthSquared target walk.finish⟩

def JunctionsApproach (w : Site) (i : Fin 4) : Prop :=
  let radii := vertexSquaredRadii w i
  radii.2.1 < radii.1 ∧ radii.2.2 < radii.2.1

-- For two points at progress i/n < j/n, the sign of the squared-distance
-- change is the sign of this integer. The suppressed factor is (j - i)/n².
def comparison (a b target : Point) (n i j : Int) : Int :=
  2 * (n * terminal a b target) - (2*n - i - j) * lengthSquared a b

def LegApproaches (a b target : Point) : Prop :=
  ∀ n i j : Int, 0 < n → 0 ≤ i → i < j → j ≤ n → comparison a b target n i j < 0

def Approaches (w : Site) (i : Fin 4) : Prop :=
  let walk := w.walks i
  LegApproaches walk.start walk.bend (w.target (region i)) ∧
  LegApproaches walk.bend walk.finish (w.target (region i))

def Retains (missing : Nat) (w v : Site) : Prop :=
  w.scale = v.scale ∧
  (missing ≠ 1 → ∀ side collar k, w.mount side collar k = v.mount side collar k) ∧
  (missing ≠ 2 → w.walks 0 = v.walks 0 ∧ w.walks 1 = v.walks 1) ∧
  (missing ≠ 3 → w.walks 2 = v.walks 2 ∧ w.walks 3 = v.walks 3) ∧
  (missing ≠ 4 → w.bellBehind = v.bellBehind) ∧
  (missing ≠ 5 → w.threePins = v.threePins)

instance (n : Nat) (w v : Site) : Decidable (Retains n w v) := by
  unfold Retains
  infer_instance

end Headland
