import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  let w := r[1]!
  let rise := r[2]!
  (List.range 4).map fun i =>
    let water := r[0]!*w + rise*(2*r[3+i]!-w)
    if 2*w*r[7+i]! < water then 1 else 0

end Survey
