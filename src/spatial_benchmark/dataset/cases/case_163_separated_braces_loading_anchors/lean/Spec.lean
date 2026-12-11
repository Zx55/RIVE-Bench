import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def candidate (s : List Int) (near far pad span : Int) : Bool :=
  let index := s[12]!
  let order := s[13]!
  let anchor0 := s[14]!
  let anchor1 := s[15]!
  let anchor2 := s[16]!
  let anchor3 := s[17]!
  let weight := s[18]!
  let overhang := s[23]!
  let p := (near + index) % 4
  let q := (order - far) % 4
  let ratings : List Int := [anchor0, anchor1, anchor2, anchor3]
  decide (p ≠ q ∧ weight < ratings[p.toNat]! + ratings[q.toNat]! ∧ pad + overhang < span)

def verdicts (s : List Int) : List Int :=
  [candidate s s[0]! s[8]! s[1]! s[19]!, candidate s s[2]! s[9]! s[3]! s[20]!, candidate s s[4]! s[10]! s[5]! s[21]!, candidate s s[6]! s[11]! s[7]! s[22]!].map (fun allowed => if allowed then 1 else 0)

end Survey
