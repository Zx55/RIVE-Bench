import SpatialProofs

namespace InspectionGuide

structure Survey where
  pinDepth : Int
  pinSide : Int
  slitDepth : Int
  slitSide : Int
  rail : Int
  sockets : List Int

def line (w : Survey) : Int :=
  w.pinSide + (w.rail - w.pinDepth) * (w.slitSide - w.pinSide) /
    (w.slitDepth - w.pinDepth)

def offset (w : Survey) (i : Nat) : Int :=
  Int.ofNat (Int.natAbs (w.sockets[i]?.getD 0 - line w))

def margin (w : Survey) (i : Nat) : Int :=
  let choices := ([0,1,2,3].filter (fun j => j != i)).map (offset w)
  (choices.foldl min 1000000) - offset w i

def decisionSet (w : Survey) : List Nat :=
  [0,1,2,3].filter (fun k => decide (0 < margin w k))

end InspectionGuide
