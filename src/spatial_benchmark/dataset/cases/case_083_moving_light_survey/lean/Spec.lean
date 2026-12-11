import SpatialProofs

namespace MovingLight

structure Survey where
  wall : Int
  frontLamp : Int
  rearLamp : Int
  frontShadow : Int
  rearShadow : Int
  sockets : List (Int × Int)

def run (w : Survey) : Int :=
  w.rearLamp - w.frontLamp + w.frontShadow - w.rearShadow

def recoveredX (w : Survey) : Int :=
  w.wall * (w.rearLamp - w.frontLamp) / run w

def recoveredY (w : Survey) : Int :=
  w.frontLamp + ((w.frontShadow - w.frontLamp) * (w.rearLamp - w.frontLamp)) / run w

def squaredDistance (w : Survey) (p : Int × Int) : Int :=
  (p.1 - recoveredX w)^2 + (p.2 - recoveredY w)^2

def margin (w : Survey) (i : Nat) : Int :=
  squaredDistance w (w.sockets[4]?.getD (0, 0)) -
  squaredDistance w (w.sockets[i]?.getD (0, 0))

def decisionSet (w : Survey) : List Nat :=
  [0, 1, 2, 3].filter (fun index => decide (0 < margin w index))

end MovingLight
