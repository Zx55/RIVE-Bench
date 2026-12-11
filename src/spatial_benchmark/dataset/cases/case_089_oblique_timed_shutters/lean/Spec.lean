import SpatialProofs

namespace ObliqueTimedShutters

structure Survey where
  targets : List Int
  initial : Int
  stop : Int
  forward : Int
  back : Int

def margin (w : Survey) (i : Nat) : Int :=
  let target := w.targets[i]?.getD 0
  let a := target
  let b := 2 * target
  let tStop := (w.stop - w.initial) * 1000 / w.forward
  let tAin := (a + 3 * (500 - w.initial)) * 1000 / (3 * w.forward)
  let tAout := (a + 3 * (1400 - w.initial)) * 1000 / (3 * w.forward)
  let tBin := (b - 6900) * 1000 / (3 * w.back)
  let tBout := (b - 14280) * 1000 / (3 * w.back)
  min (min tAout tBout) tStop - max (max tAin tBin) 0

def decisionSet (w : Survey) : List Nat :=
  [0, 1, 2, 3].filter (fun i => decide (0 < margin w i))

end ObliqueTimedShutters
