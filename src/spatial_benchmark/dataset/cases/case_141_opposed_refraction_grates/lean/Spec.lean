import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def bothVisible (s : List Int) (i : Nat) : Bool :=
  let first := 2*s[0]!
  let second := first+3*s[1]!
  -- With the measured 4:3 air slope and nWater=4/3, the sine in
  -- water is 3/5 and the corresponding tangent is exactly 3/4.
  decide (0 < s[1]! ∧ 0 < s[2]! ∧ 3*s[2]! = 4*s[3]! ∧
    2*s[i]! < first ∧ first < 2*s[i+1]! ∧
    2*s[i+2]! < second ∧ second < 2*s[i+3]!)

def verdicts (s : List Int) : List Int :=
  [4,8,12,16].map fun i => if bothVisible s i then 1 else 0

end Survey
