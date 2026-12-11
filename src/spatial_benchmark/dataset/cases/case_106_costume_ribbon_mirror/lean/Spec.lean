import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def covers (e p q x lo hi : Int) : Bool :=
  decide (24*lo < (24-x)*e+x*p ∧ (24-x)*e+x*q < 24*hi)

def verdictsWithReturn (checkReturn : Bool) (s : List Int) : List Int :=
  let p := s[2]!
  let q := s[3]!
  let slot := if s[14]! < 0 then 10 else 12
  [6,7,8,9].map fun i =>
    let eye := s[i]!
    if covers eye p q 6 s[0]! s[1]! &&
       covers eye p q 13 s[4]! s[5]! &&
       covers eye p q 16 s[slot]! s[slot+1]! &&
       (!checkReturn || covers eye p q 19 s[4]! s[5]!)
    then 1 else 0

def verdicts (s : List Int) : List Int := verdictsWithReturn true s

end Survey
