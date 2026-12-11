import SpatialProofs

namespace Survey

abbrev V := Int × Int × Int

def subtract (a b : V) : V := (a.1 - b.1, a.2.1 - b.2.1, a.2.2 - b.2.2)

def dot (a b : V) : Int := a.1*b.1 + a.2.1*b.2.1 + a.2.2*b.2.2

def hit (p s e : V) (radius : Int) : Bool :=
  let w := subtract p s
  let d := subtract e s
  let u := dot w d
  let q := dot d d
  let w2 := dot w w
  if u ≤ 0 then decide (w2 < radius*radius)
  else if q ≤ u then
    let f := subtract p e
    decide (dot f f < radius*radius)
  else decide (w2*q - u*u < radius*radius*q)

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def vertex (r : List Int) (i : Nat) : V := (r[i]!, r[i+1]!, r[i+2]!)

def verdicts (r : List Int) : List Int :=
  let start : V := if r[0]! = 1 then (0,-200,300) else (0,200,100)
  let guide := vertex r 1
  let hook := vertex r 4
  (List.range 4).map fun i =>
    let p := vertex r (7+3*i)
    if hit p start guide 27 || hit p guide hook 27 then 1
    else if hit p start guide 39 || hit p guide hook 39 then 2 else 0

end Survey
