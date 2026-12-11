import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  (List.range 4).map (fun j =>
    let i := 2+3*j
    let x := s[0]!
    let y := s[1]!
    let p := y*s[i]! - x*s[i+1]!
    let h := s[i+2]!
    if p*p > (x*x+y*y)*h*h then 1 else 0)

end Survey
