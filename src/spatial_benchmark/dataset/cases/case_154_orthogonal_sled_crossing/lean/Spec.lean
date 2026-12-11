import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["v", "w", "delay", "aA", "pA", "bA", "qA", "aB", "pB", "bB", "qB", "aC", "pC", "bC", "qC", "aD", "pD", "bD", "qD", "width", "cut", "contact", "hold"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let v := value "v"
  let w := value "w"
  let delay := value "delay"
  let width := value "width"
  let a := option "p" c-option "a" c
  let b := option "q" c-option "b" c + delay*w
  let first := option "a" c
  let crossing := option "p" c
  let contact := value "contact"
  let hold := if first < contact ∧ contact < crossing-width then value "hold" else 0
  let center := a*w + hold*v*w
  let delta := center-b*v
  decide (0<a ∧ delay*w<b ∧ (-width*(v+w)<delta ∧ delta<width*(v+w)) ∧
       max (center-width*w) (b*v-width*v) < value "cut"*v*w)

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
