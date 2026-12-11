import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["v", "w", "pA", "qA", "pB", "qB", "pC", "qC", "pD", "qD", "lo", "hi", "close"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let v := value "v"
  let w := value "w"
  let x := option "p" c
  let y := option "q" c
  let meet := y - x
  let crossing := w*x + v*y
  decide (0 < meet ∧ meet < value "close" * (v+w) ∧
      value "lo" * (v+w) < crossing ∧ crossing < value "hi" * (v+w))

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
