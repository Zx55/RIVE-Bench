import SpatialProofs

namespace RefillCabinet

open SpatialProofs

inductive Bay where
  | first | second | third | fourth
  deriving DecidableEq

inductive Mark where
  | a | b | c | d
  deriving DecidableEq

structure World where
  blue : Bay → Bool
  loop : Bay → Bool
  lane : Bay → Int
  lateral : Mark → Interval
  ahead : Mark → Bool

structure Reading where
  blue : Bay → Bool
  loop : Bay → Bool
  lane : Bay → Interval
  leftEdge : Mark → Interval
  rightEdge : Mark → Interval

def Qualifies (world : World) (bay : Bay) : Prop :=
  world.blue bay = true ∧ world.loop bay = true

instance (world : World) (bay : Bay) : Decidable (Qualifies world bay) := by
  unfold Qualifies
  infer_instance

/-- A forward normal floor ray crosses a disk exactly when the lateral span
contains its origin's lateral coordinate. The disk is wholly ahead. -/
def Reaches (world : World) (bay : Bay) (mark : Mark) : Prop :=
  world.ahead mark = true ∧ (world.lateral mark).Contains (world.lane bay)

instance (world : World) (bay : Bay) (mark : Mark) : Decidable (Reaches world bay mark) := by
  unfold Reaches Interval.Contains
  infer_instance

def Option (world : World) (mark : Mark) : Prop :=
  (Qualifies world .first ∧ Reaches world .first mark) ∨
  (Qualifies world .second ∧ Reaches world .second mark) ∨
  (Qualifies world .third ∧ Reaches world .third mark) ∨
  (Qualifies world .fourth ∧ Reaches world .fourth mark)

instance (world : World) (mark : Mark) : Decidable (Option world mark) := by
  unfold Option
  infer_instance

def Admits (reading : Reading) (world : World) : Prop :=
  (∀ bay, reading.blue bay = world.blue bay ∧ reading.loop bay = world.loop bay ∧
    (reading.lane bay).Contains (world.lane bay)) ∧
  (∀ mark, (reading.leftEdge mark).Contains (world.lateral mark).lo ∧
    (reading.rightEdge mark).Contains (world.lateral mark).hi ∧ world.ahead mark = true)

end RefillCabinet
