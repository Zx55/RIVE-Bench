import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def gateEndpoints (read : List Int) : List (Nat × Nat) :=
  (List.range 6).map fun i => (read[7 + 2*i]!.toNat, read[8 + 2*i]!.toNat)

def pedestrian (read : List Int) : List (Nat × Nat × Nat) :=
  (List.range 7).map fun i =>
    (read[19 + 3*i]!.toNat, read[20 + 3*i]!.toNat, read[21 + 3*i]!.toNat)

def oneStep (edges : List (Nat × Nat)) (seen : List Nat) : List Nat :=
  (List.range 7).filter fun node =>
    seen.contains node || edges.any fun (a, b) =>
      (node == a && seen.contains b) || (node == b && seen.contains a)

def accessible (edges : List (Nat × Nat)) : List Nat :=
  (List.range 7).foldl (fun seen _ => oneStep edges seen) [0]

def wet (read : List Int) : List Nat :=
  let gates := ((read.drop 1).zip (gateEndpoints read)).filterMap fun (h, edge) =>
    if h < read[0]! then some edge else none
  accessible gates

def verdicts (read : List Int) : List Int :=
  let inundated := wet read
  let walk := (pedestrian read).filterMap fun (a, b, basin) =>
    if inundated.contains basin then none else some (a, b)
  let reached := accessible walk
  [3,4,5,6].map fun pad => if reached.contains pad then 1 else 0

end Survey
