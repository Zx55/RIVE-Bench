import SpatialProofs

namespace StripShutters

structure Shutter where
  plane : Int
  lo : Int
  hi : Int

structure Fixture where
  low : Int
  high : Int
  shutters : List Shutter
  receivers : List (Int × Int)

def projected (p : Int × Int) (x e : Int) : Int :=
  (p.1 * e - x * p.2) / (p.1 - x)

def coverOne (w : Fixture) (lo hi : Int) : Int :=
  min (w.low - lo) (hi - w.high)

def pair (w : Fixture) (index : Nat) (i : Nat) : Int × Int :=
  let p := w.receivers[index]?.getD (0, 0)
  let sh := w.shutters[i]?.getD ⟨0, 0, 0⟩
  (projected p sh.plane sh.lo, projected p sh.plane sh.hi)

def margin (w : Fixture) (index : Nat) : Int :=
  let (a, b) := pair w index 0
  let (c, d) := pair w index 1
  let unionScore := min (coverOne w (min a c) (max b d)) (min b d - max a c)
  max (max (coverOne w a b) (coverOne w c d)) unionScore

def edgeBlocked (w : Fixture) (i : Nat) (s : Int) : Prop :=
  let a := pair w i 0
  let b := pair w i 1
  (a.1 ≤ s ∧ s ≤ a.2) ∨ (b.1 ≤ s ∧ s ≤ b.2)

instance (w : Fixture) (i : Nat) (s : Int) : Decidable (edgeBlocked w i s) := by
  unfold edgeBlocked
  infer_instance

def decisionSet (w : Fixture) : List Nat :=
  [0, 1, 2, 3].filter (fun i => decide (0 < margin w i))

end StripShutters
