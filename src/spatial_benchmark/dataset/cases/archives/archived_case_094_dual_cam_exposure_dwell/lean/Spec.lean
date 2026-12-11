import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["left_rate", "right_rate", "aA", "pA", "aB", "pB", "aC", "pC", "aD", "pD", "bA", "qA", "bB", "qB", "bC", "qC", "bD", "qD", "duration", "cut", "square_first"]

def EarlyAdmits (observed candidate : List Int) : Prop :=
  candidate.take (fields.length - 1) = observed.take (fields.length - 1)

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let a := option "a" c
  let b := option "b" c
  let p := option "p" c
  let q := option "q" c
  let left := value "left_rate"
  let right := value "right_rate"
  let squareFirst := value "square_first" = 1
  let v := if squareFirst then right else left
  let w := if squareFirst then left else right
  let lo := max (a*w) (b*v)
  let hi := min ((a+p)*w) (min ((b+q)*v) (value "cut"*v*w))
  decide (hi-lo > value "duration"*v*w)

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
