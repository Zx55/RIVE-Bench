import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def edges : List (Nat × Nat) := [(0,1),(0,2),(1,3),(1,4),(3,4),(2,4)]

def step (r : List Int) (joined : List Nat) : List Nat :=
  joined ++ (edges.zipIdx).flatMap (fun ((a,b),i) =>
    if r[i+1]! > r[0]! ∧ (joined.contains a || joined.contains b) then [a,b]
    else [])

def verdicts (r : List Int) : List Int :=
  let reached := step r (step r (step r (step r [0])))
  [1,2,3,4].map fun i => if reached.contains i then 1 else 0

end Survey
