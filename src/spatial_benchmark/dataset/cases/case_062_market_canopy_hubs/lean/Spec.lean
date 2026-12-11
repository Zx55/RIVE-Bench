import SpatialProofs

namespace Canopy

abbrev Hub := Fin 4
abbrev Key := Fin 4
abbrev Tool := Fin 3

structure ImageData where
  front : Hub → List Tool
  rear : Key → List Tool
  mate : Hub → Key
  detents : Nat
  cutter : Tool → Nat
  blueIndex : Nat
  pinkIndex : Nat

structure World where
  observed : ImageData
  leastSpoke : Nat

def Shape (w : World) : Prop :=
  0 < w.leastSpoke ∧
  (∀ i, (w.observed.front i).length = 4 ∧ (w.observed.rear i).length = 4) ∧
  (∀ i j, w.observed.mate i = w.observed.mate j → i = j) ∧
  (∀ t, 0 < w.observed.cutter t ∧ 4*w.observed.cutter t < w.observed.detents)

def Admits (e : ImageData) (w : World) : Prop :=
  w.observed = e ∧ Shape w

def pitches (e : ImageData) (i : Hub) : List Nat :=
  ((e.front i) ++ (e.rear (e.mate i)).reverse).map e.cutter

def visited (turn : Nat) (linearPitch : Nat) : Nat := linearPitch % turn

-- Laying the folded sectors flat in cyclic order gives consecutive linear
-- pitch cells. The projection to the disk must be both one-to-one and onto.
def DiskCover (turn count : Nat) : Prop :=
  0 < turn ∧
  (∀ i j, i < count → j < count → visited turn i = visited turn j → i = j) ∧
  (∀ k, k < turn → ∃ j, j < count ∧ visited turn j = k)

def wraps (e : ImageData) (i : Hub) : Prop :=
  DiskCover e.detents (pitches e i).sum

def registered (e : ImageData) (i : Hub) : Prop :=
  ((pitches e i).take 2).sum = e.blueIndex ∧
  ((pitches e i).take 6).sum = e.pinkIndex

def answer (w : World) (i : Hub) : Prop :=
  wraps w.observed i ∧ registered w.observed i

-- The physical radial lemma uses a disk of radius half the shortest spoke.
-- The two endpoints of each opposite rim project at least half that spoke
-- length along the bisector, since every cutter subtends less than 90°.
def PositiveDisk (w : World) : Prop :=
  0 < w.leastSpoke ∧ ∀ t, 0 < w.observed.cutter t ∧
    4 * w.observed.cutter t < w.observed.detents

def SameOtherViews (omitted : Fin 5) (a b : ImageData) : Prop :=
  (omitted ≠ 0 → a.front = b.front) ∧
  (omitted ≠ 1 → a.rear = b.rear) ∧
  (omitted ≠ 2 → a.mate 0 = b.mate 0 ∧ a.mate 1 = b.mate 1) ∧
  (omitted ≠ 3 → a.mate 2 = b.mate 2 ∧ a.mate 3 = b.mate 3) ∧
  (omitted ≠ 4 → a.detents = b.detents ∧ a.cutter = b.cutter ∧
    a.blueIndex = b.blueIndex ∧ a.pinkIndex = b.pinkIndex)

end Canopy
