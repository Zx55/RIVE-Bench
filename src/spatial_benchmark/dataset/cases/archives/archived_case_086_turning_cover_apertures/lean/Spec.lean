import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let w := s[0]! - s[2]!
  let h := s[1]! - s[2]!
  let cw := s[3]! = 1
  (List.range 4).map (fun j =>
    let x := s[4+2*j]! - 16
    let y := s[5+2*j]!
    let diag := x*x + y*y
    let stops := max (x*x) (y*y)
    let yWorst := if (x*y > 0) ↔ cw then diag else stops
    let xWorst := if (x*y > 0) ↔ cw then stops else diag
    if 0 ≤ w ∧ 0 ≤ h ∧ xWorst ≤ w*w ∧ yWorst ≤ h*h then 1 else 0)

end Survey
