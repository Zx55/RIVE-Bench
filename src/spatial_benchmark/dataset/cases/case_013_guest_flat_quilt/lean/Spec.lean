import SpatialProofs

namespace Quilt

abbrev Point := Int × Int

structure Band where
  lo : Int
  hi : Int

def InBand (v : Int) (band : Band) : Prop :=
  band.lo ≤ v ∧ v ≤ band.hi

structure Slat where
  x : Band
  y : Band

def Under (point : Point) (slat : Slat) : Prop :=
  InBand point.1 slat.x ∧ InBand point.2 slat.y

instance (p : Point) (s : Slat) : Decidable (Under p s) := by
  unfold Under InBand
  infer_instance

def fold (stationaryPositive : Bool) (pos : Int) : Int :=
  if stationaryPositive then
    if pos < 0 then -pos else pos
  else
    if 0 < pos then -pos else pos

def centerOffset (stationaryPositive : Bool) : Int :=
  if stationaryPositive then 600 else -600

def recentered (stationaryPositive : Bool) (pos : Int) : Int :=
  fold stationaryPositive pos - centerOffset stationaryPositive

def patchInChest (flat : Point) (first second reverse : Bool) : Point :=
  let trayX := recentered first flat.1
  let trayY := recentered second flat.2
  if reverse then (-trayX, -trayY) else (trayX, trayY)

structure Readout where
  patchX : Band
  patchY : Band
  settle : Int
  width : Bool
  length : Bool
  reversed : Bool

def Readout.Allows (r : Readout) (raw : Point) (dx dy : Int) : Prop :=
  InBand raw.1 r.patchX ∧ InBand raw.2 r.patchY ∧
  -r.settle ≤ dx ∧ dx ≤ r.settle ∧ -r.settle ≤ dy ∧ dy ≤ r.settle

def Readout.point (r : Readout) (raw : Point) (dx dy : Int) : Point :=
  let p := patchInChest raw r.width r.length r.reversed
  (p.1 + dx, p.2 + dy)

structure Boundary where
  left : Band
  right : Band
  near : Band
  far : Band

def Boundary.Allows (corner : Boundary) (slat : Slat) : Prop :=
  InBand slat.x.lo corner.left ∧ InBand slat.x.hi corner.right ∧
  InBand slat.y.lo corner.near ∧ InBand slat.y.hi corner.far

end Quilt
