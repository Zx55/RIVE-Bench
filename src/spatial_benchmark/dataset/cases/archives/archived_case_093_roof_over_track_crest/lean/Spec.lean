import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["peak", "height", "loA", "hiA", "riseA", "loB", "hiB", "riseB", "loC", "hiC", "riseC", "loD", "hiD", "riseD", "roof"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let x := option "lo" c
  let y := option "hi" c
  let crest := value "peak"
  let distance := max (x-crest) (max (crest-y) 0)
  decide (x<y ∧ option "rise" c + value "height" - distance < value "roof")

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
