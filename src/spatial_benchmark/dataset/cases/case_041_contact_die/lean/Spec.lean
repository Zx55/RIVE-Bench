import SpatialProofs

namespace ContactDie

structure Band where
  lo : Int
  hi : Int
  deriving DecidableEq

def Band.contains (b : Band) (d x : Int) : Prop :=
  b.lo * d ≤ x ∧ x ≤ b.hi * d

instance (b : Band) (d x : Int) : Decidable (b.contains d x) :=
  inferInstanceAs (Decidable (_ ∧ _))

def Band.flip (b : Band) : Band := ⟨-b.hi, -b.lo⟩

abbrev Cell := Fin 16
abbrev Coord := Fin 3 → Int
abbrev PointBand := Fin 3 → Band
def side (f : Fin 4) : Fin 6 := ⟨f.val, by omega⟩
abbrev OptionId := Fin 4

structure Chart where
  joints : List (Cell × Cell)
  denied : Cell

def neighbors (c : Chart) (prev here : Cell) : List Cell :=
  (c.joints.flatMap fun (a,b) => if a == here then [b] else if b == here then [a] else []).filter
    fun n => n != prev && (here != 0 || n != c.denied)

inductive Follow (c : Chart) : Cell → Cell → List Cell → Prop
  | dock (prev : Cell) : Follow c prev 15 []
  | tip {prev here next : Cell} {rest : List Cell} :
      here ≠ 15 → next ∈ neighbors c prev here → Follow c here next rest →
      Follow c prev here (next :: rest)

def Forced (c : Chart) (prev here : Cell) : List Cell → Prop
  | [] => here = 15
  | next :: rest => here ≠ 15 ∧ neighbors c prev here = [next] ∧ Forced c here next rest

def decForced (c : Chart) (prev here : Cell) (r : List Cell) : Decidable (Forced c prev here r) :=
  match r with
  | [] => inferInstanceAs (Decidable (here = 15))
  | next :: rest =>
      let _ := decForced c here next rest
      inferInstanceAs (Decidable (here ≠ 15 ∧ neighbors c prev here = [next] ∧ Forced c here next rest))

instance (c : Chart) (prev here : Cell) (r : List Cell) : Decidable (Forced c prev here r) :=
  decForced c prev here r

structure Pick where
  axis : Fin 3
  neg : Bool
  deriving DecidableEq

abbrev Pose := Fin 3 → Pick

def identity : Pose := fun i => ⟨i, false⟩

def eastwards : Pose := fun i => #v[Pick.mk 2 true, Pick.mk 1 false, Pick.mk 0 false].get i

def northwards : Pose := fun i => #v[Pick.mk 0 false, Pick.mk 2 true, Pick.mk 1 false].get i

def westwards : Pose := fun i => #v[Pick.mk 2 false, Pick.mk 1 false, Pick.mk 0 true].get i

def southwards : Pose := fun i => #v[Pick.mk 0 false, Pick.mk 2 false, Pick.mk 1 true].get i

def crossing (src dst : Cell) : Pose :=
  if dst.val = src.val+1 then eastwards
  else if dst.val = src.val+4 then northwards
  else if src.val = dst.val+1 then westwards
  else southwards

def compose (inner outer : Pose) : Pose := fun i =>
  let a := inner i
  let b := outer a.axis
  ⟨b.axis, a.neg ^^ b.neg⟩

def transportFrom (last : Cell) (body : Pose) : List Cell → Pose
  | [] => body
  | next :: rest => transportFrom next (compose body (crossing last next)) rest

def transport (trace : List Cell) : Pose := transportFrom 0 identity trace

def pull (t : Pose) (xyz : Coord) : Coord := fun i =>
  if (t i).neg then -(xyz (t i).axis) else xyz (t i).axis

def pullBands (t : Pose) (xyz : PointBand) : PointBand := fun i =>
  let b := xyz (t i).axis
  if (t i).neg then b.flip else b

def chooseFace (t : Pose) (probeAxis : Fin 3) : Option (Fin 6) :=
  if (t 0).axis = probeAxis then some (if (t 0).neg then 0 else 1)
  else if (t 1).axis = probeAxis then some (if (t 1).neg then 2 else 3)
  else if (t 2).axis = probeAxis then some (if (t 2).neg then 4 else 5)
  else none

def probeAxis (i : OptionId) : Fin 3 := if i.val < 2 then 2 else 0

structure Disc where
  xyz : Coord
  radius : Int

structure DiscBand where
  xyz : PointBand
  radius : Band

def DiscBand.contains (b : DiscBand) (d : Int) (actual : Disc) : Prop :=
  b.radius.contains d actual.radius ∧ ∀ i, (b.xyz i).contains d (actual.xyz i)

instance (b : DiscBand) (d : Int) (actual : Disc) : Decidable (b.contains d actual) :=
  inferInstanceAs (Decidable (b.radius.contains d actual.radius ∧ ∀ i, (b.xyz i).contains d (actual.xyz i)))

def sq (x : Int) : Int := x*x

def overlaps (a b : Disc) : Prop :=
  sq (a.xyz 0 - b.xyz 0) + sq (a.xyz 1 - b.xyz 1) + sq (a.xyz 2 - b.xyz 2) ≤ sq (a.radius+b.radius)

instance (a b : Disc) : Decidable (overlaps a b) := inferInstanceAs (Decidable (_ ≤ _))

structure World where
  scale : Int
  trace : List Cell
  probes : OptionId → Disc
  pads : Fin 6 → Fin 3 → Option Disc

structure Evidence where
  chart : Chart
  probes : OptionId → DiscBand
  pads : Fin 4 → Fin 3 → Option DiscBand

-- Both measured frame faces are clear of the die during travel. A probe
-- advances along its panel normal into a face interior. Only brass on that
-- contacted face can intersect its flat tip (all measured disks are in-face).
def recordedContact (tip : Disc) : Option Disc → Prop
  | none => False
  | some disk => overlaps tip disk

instance (tip : Disc) (pad : Option Disc) : Decidable (recordedContact tip pad) :=
  match pad with
  | none => inferInstanceAs (Decidable False)
  | some disk => inferInstanceAs (Decidable (overlaps tip disk))

def contactsOneOf (tip : Disc) (pads : Fin 3 → Option Disc) : Prop :=
  recordedContact tip (pads 0) ∨ recordedContact tip (pads 1) ∨ recordedContact tip (pads 2)

instance (tip : Disc) (pads : Fin 3 → Option Disc) : Decidable (contactsOneOf tip pads) := by
  unfold contactsOneOf
  infer_instance

def touches (w : World) (i : OptionId) : Prop :=
  match chooseFace (transport w.trace) (probeAxis i) with
  | none => False
  | some f =>
    contactsOneOf ⟨pull (transport w.trace) (w.probes i).xyz, (w.probes i).radius⟩ (w.pads f)

instance (w : World) (i : OptionId) : Decidable (touches w i) := by
  unfold touches
  split <;> infer_instance

def diskMatch (measured : Option DiscBand) (observed : Option Disc) (d : Int) : Prop :=
  match measured, observed with
  | none, none => True
  | some a, some b => a.contains d b
  | _, _ => False

instance (expected : Option DiscBand) (actual : Option Disc) (d : Int) :
    Decidable (diskMatch expected actual d) := by
  cases expected <;> cases actual <;> unfold diskMatch <;> infer_instance

structure Admits (e : Evidence) (w : World) : Prop where
  positive : 0 < w.scale
  route : Follow e.chart 0 0 w.trace
  probes : ∀ i, (e.probes i).contains w.scale (w.probes i)
  pads : ∀ f k, diskMatch (e.pads f k) (w.pads (side f) k) w.scale

def delta (a b : Band) : Band := ⟨a.lo-b.hi, a.hi-b.lo⟩

def reach (a b : DiscBand) : Band := ⟨a.radius.lo+b.radius.lo, a.radius.hi+b.radius.hi⟩

def upperAbs (b : Band) : Int := max (max (-b.lo) b.hi) 0

def lowerAbs (b : Band) : Int := max (max b.lo (-b.hi)) 0

def upperSq (a b : DiscBand) : Int :=
  let g i := upperAbs (delta (a.xyz i) (b.xyz i))
  sq (g 0) + sq (g 1) + sq (g 2)

def lowerSq (a b : DiscBand) : Int :=
  let g i := lowerAbs (delta (a.xyz i) (b.xyz i))
  sq (g 0) + sq (g 1) + sq (g 2)

def Near (a b : DiscBand) : Prop :=
  0 ≤ (reach a b).lo ∧ upperSq a b ≤ sq (reach a b).lo

def Far (a b : DiscBand) : Prop :=
  0 ≤ (reach a b).lo ∧ lowerSq a b > sq (reach a b).hi

instance (a b : DiscBand) : Decidable (Near a b) := inferInstanceAs (Decidable (_ ∧ _))

instance (a b : DiscBand) : Decidable (Far a b) := inferInstanceAs (Decidable (_ ∧ _))

def transported (t : Pose) (d : DiscBand) : DiscBand :=
  ⟨pullBands t d.xyz, d.radius⟩

-- An obstruction which penetrates the adjacent resting footprint cannot
-- admit a full quarter turn. The open rotation preserves its transverse
-- coordinate for every angle. Recessed hinges are below the swept body.
def SelectorReceipt (support outer : Band) : Prop :=
  30000 < outer.lo ∧ outer.lo ≤ support.lo ∧ support.lo < support.hi ∧
    support.hi ≤ outer.hi ∧ outer.hi < 90000

instance (support outer : Band) : Decidable (SelectorReceipt support outer) :=
  inferInstanceAs (Decidable (_ ∧ _))

end ContactDie
