import SpatialProofs

namespace YardCradle

inductive Bay where
  | a | b | c | d
  deriving DecidableEq

structure XY where
  x : Int
  y : Int
  deriving DecidableEq

structure Rect where
  west : Int
  east : Int
  south : Int
  north : Int
  deriving DecidableEq

structure Part where
  contact : Rect
  pin : XY
  deriving DecidableEq

structure Dock where
  rest : Rect
  socket : XY
  deriving DecidableEq

structure Stack where
  shoeBottom : Int
  pinTip : Int
  armBottom : Int
  restTop : Int
  mouth : Int
  floor : Int
  pinRadius : Nat
  socketRadius : Nat

structure World where
  tipped : Part
  turned : Bool
  docks : Bay → Dock
  stack : Stack

def orient (turned : Bool) (p : Part) : Part :=
  if turned then
    ⟨⟨-p.contact.east, -p.contact.west, -p.contact.north, -p.contact.south⟩,
      ⟨-p.pin.x, -p.pin.y⟩⟩
  else p

def contained (s r : Rect) : Prop :=
  r.west ≤ s.west ∧ s.east ≤ r.east ∧ r.south ≤ s.south ∧ s.north ≤ r.north

def pinClose (pin socket : XY) (stack : Stack) : Prop :=
  let dx := (pin.x - socket.x).natAbs
  let dy := (pin.y - socket.y).natAbs
  let clearance := stack.socketRadius - stack.pinRadius
  dx * dx + dy * dy ≤ clearance * clearance

def verticalSeat (s : Stack) : Prop :=
  let lift := s.restTop - s.shoeBottom
  s.floor < s.pinTip + lift ∧ s.pinTip + lift < s.mouth ∧
    s.mouth < s.armBottom + lift ∧ s.pinRadius < s.socketRadius

def fits (w : World) (bay : Bay) : Prop :=
  let part := orient w.turned w.tipped
  contained part.contact (w.docks bay).rest ∧ pinClose part.pin (w.docks bay).socket w.stack ∧
    verticalSeat w.stack

instance (w : World) (bay : Bay) : Decidable (fits w bay) := by
  unfold fits contained pinClose verticalSeat
  infer_instance

structure Evidence where
  tipped : Part
  turned : Bool
  docks : Bay → Dock

def near (actual marked : Int) : Prop :=
  marked - 20 ≤ actual ∧ actual ≤ marked + 20

def nearXY (actual marked : XY) : Prop :=
  near actual.x marked.x ∧ near actual.y marked.y

def nearRect (actual marked : Rect) : Prop :=
  near actual.west marked.west ∧ near actual.east marked.east ∧
    near actual.south marked.south ∧ near actual.north marked.north

def nearPart (actual marked : Part) : Prop :=
  nearRect actual.contact marked.contact ∧ nearXY actual.pin marked.pin

def nearDock (actual marked : Dock) : Prop :=
  nearRect actual.rest marked.rest ∧ nearXY actual.socket marked.socket

def stackRange (s : Stack) : Prop :=
  30 ≤ s.pinRadius ∧ s.pinRadius ≤ 38 ∧
    96 ≤ s.socketRadius ∧ s.socketRadius ≤ 104 ∧ verticalSeat s

def Admits (e : Evidence) (w : World) : Prop :=
  w.turned = e.turned ∧ nearPart w.tipped e.tipped ∧
    (∀ bay, nearDock (w.docks bay) (e.docks bay)) ∧ stackRange w.stack

def marginRest (s r : Rect) : Prop :=
  r.west + 40 ≤ s.west ∧ s.east + 40 ≤ r.east ∧
    r.south + 40 ≤ s.south ∧ s.north + 40 ≤ r.north

def observesFit (e : Evidence) (bay : Bay) : Prop :=
  let pose := orient e.turned e.tipped
  marginRest pose.contact (e.docks bay).rest ∧ pose.pin = (e.docks bay).socket

def pastWest (e : Evidence) (bay : Bay) : Prop :=
  (orient e.turned e.tipped).contact.west + 40 < (e.docks bay).rest.west

def pastEast (e : Evidence) (bay : Bay) : Prop :=
  (e.docks bay).rest.east + 40 < (orient e.turned e.tipped).contact.east

def pinTooEast (e : Evidence) (bay : Bay) : Prop :=
  (e.docks bay).socket.x + 114 < (orient e.turned e.tipped).pin.x

instance (e : Evidence) (bay : Bay) : Decidable (observesFit e bay) := by
  unfold observesFit marginRest
  infer_instance

instance (e : Evidence) (bay : Bay) : Decidable (pastWest e bay) := by
  unfold pastWest
  infer_instance

instance (e : Evidence) (bay : Bay) : Decidable (pastEast e bay) := by
  unfold pastEast
  infer_instance

instance (e : Evidence) (bay : Bay) : Decidable (pinTooEast e bay) := by
  unfold pinTooEast
  infer_instance

end YardCradle
