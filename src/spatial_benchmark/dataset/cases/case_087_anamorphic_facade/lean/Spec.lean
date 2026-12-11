import SpatialProofs

namespace StripeSeam

structure Layout where
  firstDepth : Int
  farDepth : Int
  firstEnd : Int
  farEnd : Int
  eyes : List Int

def gap (w : Layout) (i : Nat) : Int :=
  let e := w.eyes[i]?.getD 0
  let a := w.firstEnd - e
  let b := w.farEnd - e
  (1000 * Int.ofNat (Int.natAbs (w.farDepth * a - w.firstDepth * b))) /
    (w.firstDepth * w.farDepth + a * b)

def margin (w : Layout) (i : Nat) : Int :=
  let choices := ([0,1,2,3].filter (fun j => j != i)).map (gap w)
  (choices.foldl min 1000000) - gap w i

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun k => decide (0 < margin w k))

end StripeSeam
