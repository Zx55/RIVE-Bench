import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def cubeTop (a : Int) : Int := (max 0 a)^3

def volumeNumer (read : List Int) (row : Nat) : Int :=
  let i := 4 + row * 4
  let level (s t : Nat) := cubeTop (read[2]! - read[0]! * read[i+s]! - read[1]! * read[i+t]!)
  level 0 2 - level 0 3 - level 1 2 + level 1 3

def verdicts (read : List Int) : List Int :=
  let threshold := 6 * read[0]! * read[1]! * read[3]!
  (List.range 4).map fun row => if volumeNumer read row ≥ threshold then 1 else 0

end Survey
