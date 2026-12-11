import SpatialProofs

namespace SwivelRack

structure Row where
  a : Int
  b : Int
  c : Int
  d : Int

def Row.hook (row : Row) : Fin 4 → Int
  | 0 => row.a
  | 1 => row.b
  | 2 => row.c
  | 3 => row.d

structure World where
  upper : Bool
  socketX : Int
  radiusAlong : Int
  upperRight : Bool
  lowerRight : Bool
  row : Row

structure Band where
  lo : Int
  hi : Int

def Band.In (band : Band) (x : Int) : Prop := band.lo ≤ x ∧ x ≤ band.hi

structure Evidence where
  beforeX : Band
  afterX : Band
  radiusAlong : Band
  upperRight : Bool
  lowerRight : Bool

-- This rotates a photographed socket in the horizontal plane, scaled by 25.
def turnedX25 (world : World) : Int :=
  24 * world.socketX + (if world.upper then 7 else -7) * world.radiusAlong

def Seen (obs : Evidence) (world : World) : Prop :=
  obs.beforeX.In world.socketX ∧
  25 * obs.afterX.lo ≤ turnedX25 world ∧ turnedX25 world ≤ 25 * obs.afterX.hi ∧
  obs.radiusAlong.In world.radiusAlong ∧
  world.upperRight = obs.upperRight ∧ world.lowerRight = obs.lowerRight ∧
  (⟨1051, 1091⟩ : Band).In world.row.a ∧
  (⟨-645, -605⟩ : Band).In world.row.b ∧
  (⟨-1072, -1032⟩ : Band).In world.row.c ∧
  (⟨621, 661⟩ : Band).In world.row.d

def fromLeft : Evidence := ⟨⟨-239,-181⟩, ⟨-28,28⟩, ⟨675,765⟩, true, false⟩
def fromRight : Evidence := ⟨⟨181,239⟩, ⟨-28,28⟩, ⟨675,765⟩, true, false⟩

def rightPark (world : World) : Bool :=
  if world.upper then world.upperRight else world.lowerRight

def parkedX (world : World) : Int :=
  if rightPark world then world.radiusAlong else -world.radiusAlong

def parkedY (world : World) : Int :=
  -460 + (if rightPark world then world.socketX else -world.socketX)

def parkedZ (world : World) : Int := if world.upper then 1357 else 1007

def gap (x y : Int) : Nat := (x-y).natAbs

def square (x : Nat) : Nat := x*x

-- All four hooks share their height and wall-normal offset.
def score (world : World) (index : Fin 4) : Nat :=
  square (gap (parkedX world) (world.row.hook index)) +
  square (gap (parkedY world) (-126)) + square (gap (parkedZ world) 535)

def Closest (world : World) (index : Fin 4) : Prop :=
  ∀ other : Fin 4, other ≠ index → score world index < score world other

end SwivelRack
