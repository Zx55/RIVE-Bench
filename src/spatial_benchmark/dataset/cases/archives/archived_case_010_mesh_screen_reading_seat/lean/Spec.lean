import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def axisFits (read : List Int) (eye axis hole : Nat) : Bool :=
  let depth := read[3]! - read[0]!
  let sub := read[hole+1]! - read[0]!
  let camera := read[4+2*eye+axis]!
  let near := read[12+hole*4+axis*2]! * depth
  let far := read[13+hole*4+axis*2]! * depth
  ([0,1] : List Nat).all fun endpoint =>
    let target := read[20+2*axis+endpoint]!
    let hit := camera*(depth-sub) + target*sub
    decide (near < hit ∧ hit < far)

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun eye =>
    if axisFits read eye 0 0 && axisFits read eye 1 0 &&
      axisFits read eye 0 1 && axisFits read eye 1 1 then 1 else 0

end Survey
