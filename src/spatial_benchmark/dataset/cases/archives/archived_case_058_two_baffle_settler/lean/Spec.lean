import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let st := r[4]!
  let su := r[5]!
  let lows := [0,st,su,max st r[6]!,min (max st r[7]!) (max su r[8]!),max su r[9]!]
  (List.range 4).map fun i =>
    let n := r[i]!.toNat
    if max lows[n]! r[10+i]! < r[14]! then 1 else 0

end Survey
