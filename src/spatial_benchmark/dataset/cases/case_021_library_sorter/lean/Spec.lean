import SpatialProofs

namespace LibrarySorter

open SpatialProofs (Interval)

inductive Eye where
  | east | west
  deriving DecidableEq

inductive Stop where
  | near | middle | far
  deriving DecidableEq

inductive Choice where
  | a | b | c | d
  deriving DecidableEq

def cameraX : Eye → Int
  | .east => 2660
  | .west => -2660

-- Denominator of the affine interpolation at an aperture plane, always positive.
def den (y : Int) : Int := y + 2100

def crossingNumerator (cameraCoord pointCoord y faceY : Int) : Int :=
  cameraCoord * (y - faceY) + pointCoord * (faceY + 2100)

-- Tab extent includes the independently measured absolute uncertainty at an end stop.
def corners (center halfWidth : Int) : List (Int × Int × Int × Int) :=
  [-140, 0].flatMap fun f => [1410, 1480].flatMap fun y =>
  [center - halfWidth, center + halfWidth].flatMap fun x =>
  [1450, 1630].map fun z => (f, y, x, z)

def clearAcrossAperture (e : Eye) (center halfWidth : Int) : Bool :=
  (corners center halfWidth).all fun (f, y, x, z) =>
    let xn := crossingNumerator (cameraX e) x y f
    let zn := crossingNumerator 1540 z y f
    decide (-410 * den y < xn ∧ xn < 410 * den y ∧
      1270 * den y < zn ∧ zn < 1855 * den y)

def entirelyOutsideAperture (e : Eye) (center halfWidth : Int) : Bool :=
  let coords := (corners center halfWidth).map fun (f, y, x, _) =>
    (crossingNumerator (cameraX e) x y f, den y)
  (coords.all fun (u, d) => decide (u > 410 * d)) ||
    (coords.all fun (u, d) => decide (u < -410 * d))

structure Mouth where
  left : Int
  right : Int
  front : Int
  back : Int

structure World where
  site : Stop
  x : Int
  y : Int
  mouth : Choice → Mouth

def catches (w : World) (c : Choice) : Prop :=
  let m := w.mouth c
  m.left < w.x - 18 ∧ w.x + 18 < m.right ∧
    m.front < w.y - 18 ∧ w.y + 18 < m.back

instance (w : World) (c : Choice) : Decidable (catches w c) := by
  unfold catches
  infer_instance

structure MouthBands where
  left : Interval
  right : Interval
  front : Interval
  back : Interval

def MouthFits (s : MouthBands) (m : Mouth) : Prop :=
  s.left.Contains m.left ∧ s.right.Contains m.right ∧
  s.front.Contains m.front ∧ s.back.Contains m.back

structure Evidence where
  remainingX : Interval
  releaseY : Interval
  trays : Choice → MouthBands
  eastShowsTab : Bool
  westShowsTab : Bool

structure Admissible (e : Evidence) (w : World) : Prop where
  nearWouldShow : w.site = .near → e.eastShowsTab = true
  farWouldShow : w.site = .far → e.westShowsTab = true
  middleX : w.site = .middle → e.remainingX.Contains w.x
  lineY : e.releaseY.Contains w.y
  observedMouth : ∀ c, MouthFits (e.trays c) (w.mouth c)

def SourceCatches (e : Evidence) (c : Choice) : Prop :=
  (e.trays c).left.hi < e.remainingX.lo - 18 ∧
  e.remainingX.hi + 18 < (e.trays c).right.lo ∧
  (e.trays c).front.hi < e.releaseY.lo - 18 ∧
  e.releaseY.hi + 18 < (e.trays c).back.lo

def SourceMisses (e : Evidence) (c : Choice) : Prop :=
  (e.trays c).left.lo ≥ e.remainingX.hi + 18 ∨
  e.remainingX.lo - 18 ≥ (e.trays c).right.hi

instance (e : Evidence) (c : Choice) : Decidable (SourceCatches e c) := by
  unfold SourceCatches
  infer_instance

instance (e : Evidence) (c : Choice) : Decidable (SourceMisses e c) := by
  unfold SourceMisses
  infer_instance

structure Solid where
  x0 : Int
  x1 : Int
  y0 : Int
  y1 : Int
  z0 : Int
  z1 : Int

def missesSweep (w : World) (s : Solid) : Bool :=
  decide (s.x1 ≤ w.x - 18 ∨ w.x + 18 ≤ s.x0 ∨ s.y1 ≤ w.y - 18 ∨
    w.y + 18 ≤ s.y0 ∨ s.z1 ≤ 366 ∨ 1406 ≤ s.z0)

def clearSweep (w : World) (solids : List Solid) : Bool :=
  solids.all (missesSweep w)

end LibrarySorter
