import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def axisClear (lo hi bottom top fullDepth : Int) : Bool :=
  decide (hi < bottom * fullDepth ∨ top * fullDepth < lo)

def checkMask (s : List Int) (i j : Nat) (trainLo trainHi : Int) : Bool :=
  let y := s[0]!
  let full := s[1]!
  let a := full - y
  let eye := s[2]! + s[i+2]!
  let xLo := a * trainLo + y * s[11]!
  let xHi := a * trainHi + y * s[12]!
  let zLo := a * eye + y * s[13]!
  let zHi := a * eye + y * s[14]!
  axisClear xLo xHi s[j]! s[j+1]! full || axisClear zLo zHi s[j+2]! s[j+3]! full

def verdicts (s : List Int) : List Int :=
  [15,18,21,24].map fun i =>
    if checkMask s i 3 s[i]! s[i+1]! && checkMask s i 7 s[i]! s[i+1]!
    then 1 else 0

def endpointVerdicts (s : List Int) : List Int :=
  [15,18,21,24].map fun i =>
    if [s[i]!, s[i+1]!].all fun t => checkMask s i 3 t t && checkMask s i 7 t t
    then 1 else 0

end Survey
