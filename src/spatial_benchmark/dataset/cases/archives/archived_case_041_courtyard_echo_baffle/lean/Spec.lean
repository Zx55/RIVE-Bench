import SpatialProofs

namespace CourtyardEcho

structure Court where
  x : Int
  y : Int
  first : Int
  last : Int
  screen : Int
  low : Int
  high : Int
  microphones : List (Int × Int)

def distSq (w : Court) (p : Int × Int) : Int :=
  (p.1 - w.x)^2 + (p.2 + w.y)^2

def margin (w : Court) (i : Nat) : Int :=
  let p := w.microphones[i]?.getD (0, 0)
  let r := w.microphones[4]?.getD (0, 0)
  let hit := (w.x * p.2 + p.1 * w.y) / (p.2 + w.y)
  let cross := -w.y + (p.2 + w.y) * (w.screen - w.x) / (p.1 - w.x)
  min (min (hit - w.first) (w.last - hit))
    (min (max (w.low - cross) (cross - w.high))
     ((distSq w r - distSq w p) / 10000))

def decisionSet (w : Court) : List Nat :=
  [0, 1, 2, 3].filter (fun i => decide (0 < margin w i))

end CourtyardEcho
