import SpatialProofs

namespace EllipticalDrumFrames

structure Survey where
  x : Int
  y : Int
  diagonal : Int
  frames : List (Int × Int × Int)

def principalPair (w : Survey) (key : Int) : Int × Int :=
  let complementary := w.x + w.y - w.diagonal
  if key = 0 then (w.x, w.y)
  else if 0 < key then (w.diagonal, complementary) else (complementary, w.diagonal)

theorem diagonalWidthsSum (w : Survey) : (principalPair w 1).1 + (principalPair w 1).2 = w.x + w.y := by
  simp [principalPair]
  omega

#print axioms diagonalWidthsSum

def margin (w : Survey) (i : Nat) : Int :=
  let (a, b, key) := w.frames[i]?.getD (0, 0, 0)
  let (x, y) := principalPair w key
  min (a^2 - x) (b^2 - y)

def decisionSet (w : Survey) : List Nat :=
  [0, 1, 2, 3].filter (fun i => decide (0 < margin w i))

end EllipticalDrumFrames
