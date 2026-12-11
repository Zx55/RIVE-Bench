import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop :=
  candidate = observed

def candidate (s : List Int) (basin insert entry : Int) : Bool :=
  let area0 := s[0]!
  let rim0 := s[1]!
  let area1 := s[2]!
  let rim1 := s[3]!
  let area2 := s[4]!
  let rim2 := s[5]!
  let area3 := s[6]!
  let rim3 := s[7]!
  let sleeve := s[8]!
  let raised := s[9]!
  let pedestal := s[10]!
  let lo := s[23]!
  let hi := s[24]!
  let mate := (basin + sleeve) % 4
  let rims : List Int := [rim0, rim1, rim2, rim3]
  let areas : List Int := [area0, area1, area2, area3]
  let first := min rims[basin.toNat]! (rims[mate.toNat]! + raised)
  let volume := areas[basin.toNat]! * first + areas[mate.toNat]! * (first - raised)
    - insert * max (first - pedestal) 0
  decide (5 * lo < volume ∧ volume < 5 * hi ∧ entry < first)

def verdicts (s : List Int) : List Int :=
  [candidate s s[11]! s[12]! s[13]!, candidate s s[14]! s[15]! s[16]!, candidate s s[17]! s[18]! s[19]!, candidate s s[20]! s[21]! s[22]!].map (fun allowed => if allowed then 1 else 0)

end Survey
