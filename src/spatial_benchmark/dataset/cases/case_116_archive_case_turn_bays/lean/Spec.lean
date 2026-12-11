import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

abbrev Pose := Nat × Nat

def neighbor (read : List Int) (pose : Pose) : List Pose :=
  let (room, axis) := pose
  let wide := read[0]! = 1
  let noStep := read[1]! = 0
  let neckWide := read[2]! = 0
  let extraTurn := read[3]! = 1
  let edges := [(0,1,0,false), (1,2,0,false), (2,3,0,false), (2,4,1,true),
    (1,5,1,wide), (5,6,0,true), (6,9,1,false),
    (9,10,0,false), (3,7,1,neckWide)]
  let edges := if noStep then (5,8,1,false) :: edges else edges
  let mates := edges.filterMap fun (lo, hi, dir, fits) =>
    if fits || axis == dir then
      if room == lo then some (hi, axis)
      else if room == hi then some (lo, axis)
      else none
    else none
  if room == 5 || room == 9 || (room == 3 && extraTurn) then
    (room, 1-axis) :: mates
  else mates

def close (read : List Int) : Nat → List Pose → List Pose
  | 0, known => known
  | n+1, known => close read n ((known ++ known.flatMap (neighbor read)).eraseDups)

def verdicts (read : List Int) : List Int :=
  let reachable := close read 11 [(0,0)]
  [4,8,10,7].map fun terminal =>
    if reachable.any (fun pair => pair.1 == terminal) then 1 else 0

end Survey
