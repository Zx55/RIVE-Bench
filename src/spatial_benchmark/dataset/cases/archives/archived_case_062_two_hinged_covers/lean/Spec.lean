import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def withoutInstalledFrame (r : List Int) : List Int :=
  r.take 16 ++ r.drop 18

abbrev P := Int × Int

def moved (r : List Int) (i : Nat) (start : Nat) (axis : Int) : P :=
  let x := r[start+2*i]!
  let y := r[start+2*i+1]!
  if axis = 0 then (4-x,y) else (x,4-y)

def verdicts (r : List Int) : List Int :=
  let a := (List.range 4).map fun i => moved r i 0 r[16]!
  let b := (List.range 4).map fun i => moved r i 8 r[17]!
  (List.range 4).map fun i =>
    let p := (r[18+2*i]!,r[19+2*i]!)
    if p ∈ a ∧ p ∈ b then 1 else 0

end Survey
