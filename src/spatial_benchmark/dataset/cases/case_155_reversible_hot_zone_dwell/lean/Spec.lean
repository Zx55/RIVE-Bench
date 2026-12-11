import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String :=
  ["shelf", "dwell", "circle_rate", "square_rate", "engaged",
   "aA", "bA", "aB", "bB", "aC", "bC", "aD", "bD",
   "pA", "qA", "pB", "qB", "pC", "qC", "pD", "qD", "minimum"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let a := option "a" c
  let b := option "b" c
  let p := option "p" c
  let q := option "q" c
  let v := if value "engaged" = 1 then value "square_rate" else value "circle_rate"
  let h := value "shelf"
  let d := value "dwell"
  let out := max 0 (min b q-max a p)*v
  let back := max 0 (min (h*v+d*v+(h-a)) (q*v) - max (h*v+d*v+(h-b)) (p*v))
  decide (0≤a ∧ a<b ∧ b<h ∧ 0≤p ∧ p<q ∧ out+back>value "minimum"*v)

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
