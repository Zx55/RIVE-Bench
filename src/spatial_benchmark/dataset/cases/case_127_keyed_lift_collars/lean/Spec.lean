import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def exactClearance (s : List Int) (i knot : Nat) : Bool :=
  let x0 := s[knot]!
  let y0 := s[knot+1]!
  let x1 := s[knot+2]!
  let y1 := s[knot+3]!
  let low := max s[i]! y0
  let high := min s[i+1]! y1
  let scale := y1-y0
  let checkHeight (z : Int) :=
    let centered := (s[0]! - x0)*scale-(x1-x0)*(z-y0)
    decide (s[i+2]!*scale < centered+s[1]!*scale ∧ centered+s[2]!*scale < s[i+3]!*scale)
  if high < low then true else checkHeight low && checkHeight high

def verdicts (s : List Int) : List Int :=
  let first := if s[0]! = 0 then 3 else 13
  [23,27,31,35].map fun i =>
    let inRange := decide (s[first+1]! ≤ s[i]! ∧ s[i]! < s[i+1]!)
    let withinLift := decide (s[i+1]! ≤ s[first+9]!)
    if inRange && withinLift && [first,first+2,first+4,first+6].all (exactClearance s i) then 1 else 0

end Survey
