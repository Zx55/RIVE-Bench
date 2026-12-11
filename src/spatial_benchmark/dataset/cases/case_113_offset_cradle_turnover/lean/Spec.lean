import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def endpoints (r : List Int) (i : Nat) : Int × Int × Int :=
  let x := r[3*i]!
  let y := r[3*i+1]!
  let z := r[3*i+2]!
  let yaw := if r[6]! = 1 then 1 else (-1 : Int)
  let roll := if r[7]! = 1 then 1 else (-1 : Int)
  (r[8]! - yaw*y, r[9]! - roll*(z-r[10]!), r[10]! + roll*(yaw*x-r[9]!))

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let j := 11 + 3*i
    let socket := (r[j]!, r[j+1]!, r[j+2]!)
    if socket = endpoints r 0 ∨ socket = endpoints r 1 then 1 else 0

end Survey
