import SpatialProofs
import Lean

namespace Cradle

structure Band where
  lo : Int
  hi : Int

def Band.contains (p : Band) (scale x : Int) : Prop :=
  p.lo * scale ≤ x ∧ x ≤ p.hi * scale

instance (p : Band) (s x : Int) : Decidable (p.contains s x) := by
  unfold Band.contains
  infer_instance

structure Offsets where
  west : Int
  south : Int
  east : Int
  north : Int
  deriving DecidableEq

structure Motion where
  u : Int
  v : Int
  omega : Int
  deriving DecidableEq

def leftGap (q : Offsets) (m : Motion) : Int := m.u - m.omega * q.west
def rightGap (q : Offsets) (m : Motion) : Int := -m.u + m.omega * q.east
def bottomGap (q : Offsets) (m : Motion) : Int := m.v + m.omega * q.south
def topGap (q : Offsets) (m : Motion) : Int := -m.v - m.omega * q.north

def Feasible (q : Offsets) (m : Motion) : Prop :=
  0 ≤ leftGap q m ∧ 0 ≤ rightGap q m ∧ 0 ≤ bottomGap q m ∧ 0 ≤ topGap q m

def StrictMotion (q : Offsets) (m : Motion) : Prop :=
  0 < leftGap q m ∧ 0 < rightGap q m ∧ 0 < bottomGap q m ∧
  0 < topGap q m ∧ m.omega ≠ 0

def Locked (q : Offsets) : Prop :=
  ∀ m : Motion, Feasible q m → m = ⟨0,0,0⟩

instance (q : Offsets) (m : Motion) : Decidable (StrictMotion q m) := by
  unfold StrictMotion
  infer_instance

def opposite (q : Offsets) : Prop :=
  (q.west < q.east ∧ q.north > q.south) ∨
  (q.east < q.west ∧ q.south > q.north)

def sameSense (q : Offsets) : Prop :=
  (q.west < q.east ∧ q.north < q.south) ∨
  (q.east < q.west ∧ q.south < q.north)

instance (q : Offsets) : Decidable (opposite q) := by
  unfold opposite
  infer_instance

instance (q : Offsets) : Decidable (sameSense q) := by
  unfold sameSense
  infer_instance

structure Stops where
  east : Int
  north : Int
  deriving DecidableEq

structure StopBands where
  east : Band
  north : Band

structure Plate where
  halfX : Int
  halfY : Int
  bevel : Int
  radius : Int
  slabBottom : Int
  slabTop : Int
  rollerBottom : Int
  rollerTop : Int
  housingFrontOfAxis : Int

structure World where
  scale : Int
  west : Int
  south : Int
  alternative : Fin 4 → Stops
  plate : Plate

structure Source where
  west : Band
  south : Band
  alternative : Fin 4 → StopBands

def World.offsets (w : World) (i : Fin 4) : Offsets :=
  ⟨w.west,w.south,(w.alternative i).east,(w.alternative i).north⟩

def World.fits (w : World) (s : Source) : Prop :=
  0 < w.scale ∧ s.west.contains w.scale w.west ∧ s.south.contains w.scale w.south ∧
  ∀ i, (s.alternative i).east.contains w.scale (w.alternative i).east ∧
       (s.alternative i).north.contains w.scale (w.alternative i).north

-- Flat faces are the four support planes of the slab. Roller cylinders sit
-- beyond them, exactly one radius away, with vertical flank overlap.
structure RollerCenters where
  westX : Int
  eastX : Int
  southY : Int
  northY : Int

def centers (p : Plate) : RollerCenters :=
  ⟨-p.halfX-p.radius,p.halfX+p.radius,-p.halfY-p.radius,p.halfY+p.radius⟩

def TangentWithoutOverlap (p : Plate) (q : Offsets) : Prop :=
  let c := centers p
  0 < p.bevel ∧ p.bevel < p.halfY ∧ 0 < p.radius ∧
  0 < p.housingFrontOfAxis ∧ p.housingFrontOfAxis < p.radius ∧
  p.slabBottom < p.rollerBottom ∧
  p.rollerBottom < p.rollerTop ∧ p.rollerTop < p.slabTop ∧
  -p.halfY < q.west ∧ q.west < p.halfY-p.bevel ∧
  -p.halfY < q.east ∧ q.east < p.halfY ∧
  -p.halfX < q.south ∧ q.south < p.halfX ∧
  -p.halfX+p.bevel < q.north ∧ q.north < p.halfX ∧
  c.westX + p.radius = -p.halfX ∧ c.eastX-p.radius = p.halfX ∧
  c.southY + p.radius = -p.halfY ∧ c.northY-p.radius = p.halfY

instance (p : Plate) (q : Offsets) : Decidable (TangentWithoutOverlap p q) := by
  unfold TangentWithoutOverlap
  infer_instance

instance (w : World) (s : Source) : Decidable (w.fits s) := by
  unfold World.fits
  infer_instance

-- At a finite rotated pose, strictly positive support-plane separation from
-- each complete disk certifies the unchanged rollers miss the entire plate.
def FiniteClearance (p : Plate) (q : Offsets)
    (cosN sinN rotD dxN dyN moveD : Int) : Prop :=
  let c := centers p
  let x (v : Int) := moveD*v-dxN
  let y (v : Int) := moveD*v-dyN
  0 < rotD ∧ 0 < moveD ∧ cosN*cosN+sinN*sinN=rotD*rotD ∧ sinN ≠ 0 ∧
  (p.halfX+p.radius)*rotD*moveD < -cosN*x c.westX-sinN*y q.west ∧
  (p.halfX+p.radius)*rotD*moveD < cosN*x c.eastX+sinN*y q.east ∧
  (p.halfY+p.radius)*rotD*moveD < sinN*x q.south-cosN*y c.southY ∧
  (p.halfY+p.radius)*rotD*moveD < -sinN*x q.north+cosN*y c.northY

instance (p : Plate) (q : Offsets) (c s a x y b : Int) :
    Decidable (FiniteClearance p q c s a x y b) := by
  unfold FiniteClearance
  infer_instance

def Retains (missing : Nat) (w v : World) : Prop :=
  w.scale = v.scale ∧
  (missing ≠ 1 → w.west = v.west) ∧
  (missing ≠ 2 → w.south = v.south) ∧
  (missing ≠ 3 → w.alternative 0 = v.alternative 0 ∧ w.alternative 1 = v.alternative 1) ∧
  (missing ≠ 4 → w.alternative 2 = v.alternative 2 ∧ w.alternative 3 = v.alternative 3)

instance (n : Nat) (w v : World) : Decidable (Retains n w v) := by
  unfold Retains
  infer_instance

end Cradle
