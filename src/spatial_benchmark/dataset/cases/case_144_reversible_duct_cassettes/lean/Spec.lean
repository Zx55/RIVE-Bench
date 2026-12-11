import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let supplied := (List.range 4).filter (fun i => s[1+i]! = 1)
  let middle := (supplied.map (fun i => s[5+i]!)).filter (fun i => i != s[0]!)
  let core := 14 + 4 * s[13]!.toNat
  let bridged := middle.map (fun i => 3 - s[core+i.toNat]!)
  let output := bridged.map (fun i => s[9+i.toNat]!)
  [0,1,2,3].map (fun i => if output.contains i then 1 else 0)

end Survey
