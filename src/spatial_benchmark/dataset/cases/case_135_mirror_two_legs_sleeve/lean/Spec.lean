import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def sees (s : List Int) (y : Int) : Bool :=
  let mirror := 12*y+20*s[4]!
  let first := 18*y+14*s[4]!
  let second := 6*y+26*s[4]!
  let clear (v : Int) := v < 16*s[2]! ∨ 16*s[3]! < v
  decide (16*s[0]! < mirror ∧ mirror < 16*s[1]! ∧ clear first ∧ clear second)

def verdicts (s : List Int) : List Int :=
  [5,6,7,8].map fun i => if sees s s[i]! then 1 else 0

end Survey
