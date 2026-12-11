import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun i =>
    let x := read[4*i]!
    if [1,2,3].all (fun j => decide ((x-read[4*i+j]!).natAbs*100+32 <
          if j = 1 then read[16+i]! else 49)) then 1 else 0

end Survey
