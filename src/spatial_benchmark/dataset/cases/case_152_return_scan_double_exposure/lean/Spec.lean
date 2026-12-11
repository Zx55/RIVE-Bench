import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["turn", "speed", "pA", "qA", "pB", "qB", "pC", "qC", "pD", "qD", "gA", "hA", "gB", "hB", "gC", "hC", "gD", "hD", "stop"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let x := option "p" c
  let y := option "q" c
  let e := option "g" c
  let f := option "h" c
  let r := value "turn"
  let v := value "speed"
  let a := r + (r-y)*v
  let b := r + (r-x)*v
  decide (x<y ∧ y<r ∧ e<f ∧ max x e < min y f ∧
    max a e < min b (min f (value "stop")))

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
