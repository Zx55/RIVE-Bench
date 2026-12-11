import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def accepts (s : List Int) (i : Nat) : Bool :=
  decide (s[0]! < s[i]! - s[5]!)

def verdicts (s : List Int) : List Int :=
  [1, 2, 3, 4].map fun i => if accepts s i then 1 else 0

end Survey
