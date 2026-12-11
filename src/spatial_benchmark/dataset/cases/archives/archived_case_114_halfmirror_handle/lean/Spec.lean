import SpatialProofs

namespace HalfMirrorHandle

structure Layout where
  reflected : Bool
  pane : Int
  pegs : List Int
  rail : Int
  mats : List Int

abbrev sameProjectedPoint (w : Layout) : Prop :=
  2 * w.pane - w.pegs[0]! = w.pegs[1]! ∧
    w.pegs[0]! < w.pane ∧ w.pane < w.pegs[1]!

def dist (w : Layout) (i : Nat) : Int :=
  let x := (if w.reflected then w.pegs[0]! else w.pegs[1]!) - w.mats[2*i]!
  let y := w.rail - w.mats[2*i+1]!
  x*x + y*y

def margin (w : Layout) (i : Nat) : Int :=
  let candidates := ([0,1,2,3].filter (fun j => j != i)).map (fun j => dist w j - dist w i)
  candidates.foldl min 1000000000 / 1000

def decisionSet (w : Layout) : List Nat :=
  [0,1,2,3].filter (fun i => decide (0 < margin w i))

end HalfMirrorHandle
