import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

abbrev Threshold := Nat × Nat × Nat

def edges (read : List Int) : List Threshold :=
  ((List.range 4).flatMap fun i => [(i,i+1,i), (i+1,i,i)]) ++
  (if read[0]! = 0 then [(0,3,4)] else []) ++
  (if read[2]! = 1 then [(1,5,5), (5,1,5)] else []) ++
  (if read[3]! = 0 then [(3,4,6)] else []) ++
  (let target := read[1]!.toNat
   if read[4]! = 1 then [(5,target,7)] else [(target,5,7)]) ++
  [(4,5,8)] ++ (if read[5]! = 0 then [(5,4,8)] else [])

def reach (thresholds : List Threshold) : Nat → List Nat → List Nat
  | 0, known => known
  | fuel+1, known =>
    let added := thresholds.filterMap fun (a,b,_) =>
      if known.contains a then some b else none
    reach thresholds fuel ((known ++ added).eraseDups)

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun door =>
    if (reach ((edges read).filter fun e => e.2.2 != door) 7 [0]).contains 4
      then 0 else 1

end Survey
