import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let e := s[0]!
  (List.range 4).map (fun i =>
    let j := 1 + 8*i
    let xr := s[j]!
    let d := s[j+1]!
    let ur := s[j+2]!
    let v := s[j+3]!
    let yr := s[j+4]!
    let n := s[j+5]!
    let wr := s[j+6]!
    let k := s[j+7]!
    let red := Int.ofNat (((xr-e)*v - (ur-e)*d).natAbs)
    let teal := Int.ofNat (((yr-e)*k - (wr-e)*n).natAbs)
    if red*n*k > teal*d*v then 1 else 0)

end Survey
