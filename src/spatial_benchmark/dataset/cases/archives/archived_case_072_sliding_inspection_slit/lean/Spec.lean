import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i =>
    let dn := r[3]!
    let df := r[4]!
    let yn := r[6 + 2*i]! - 12
    let yf := r[7 + 2*i]! - 12
    let d := r[0]!
    let lower := max (0 : Int) (max (r[1]! * dn - d*yn) (r[1]! * df - d*yf))
    let upper := min (d*r[5]!) (min (r[2]! * dn - d*yn) (r[2]! * df - d*yf))
    if lower < upper then 1 else 0

end Survey
