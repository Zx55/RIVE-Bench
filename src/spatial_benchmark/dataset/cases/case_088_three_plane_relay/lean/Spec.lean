import SpatialProofs

namespace ThreePlaneRelay

structure Survey where
  studs : List (Int × Int)
  first : Int
  second : Int
  third : Int
  short : Int
  long : Int
  y0 : Int
  y1 : Int
  z0 : Int
  z1 : Int
  exitX : Int

def margin (w : Survey) (i : Nat) : Int :=
  let p := w.studs[i]?.getD (0, 0)
  let x := w.first + p.1
  let y := w.second + p.2
  let z := w.third - x
  let forward := min (min x (y - p.1)) (min (z - p.2) (x - w.exitX))
  let middle := min (x - w.short) (w.long - x)
  let opening := min (min (y - w.y0) (w.y1 - y)) (min (z - w.z0) (w.z1 - z))
  min forward (min middle opening)

def decisionSet (w : Survey) : List Nat :=
  [0, 1, 2, 3].filter (fun i => decide (0 < margin w i))

end ThreePlaneRelay
