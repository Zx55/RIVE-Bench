import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def verdicts (s : List Int) : List Int :=
  let advance (a : Int) := (s[2]! * (a-s[0]!)) % 12
  let stop := advance s[1]!
  let touch (i : Nat) :=
    if s[i+1]! < s[3]! ∧ s[3]! < s[i+2]! then advance s[i]! else 12
  [4,13,22,31].map fun i =>
    let red := min (touch i) (touch (i+3))
    let blue := touch (i+6)
    if 0 < red ∧ red < blue ∧ blue < stop then 1 else 0

end Survey
