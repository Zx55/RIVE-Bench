import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def overlap (x y a b : Int) : Int := max 0 (min y b - max x a)

def verdicts (s : List Int) : List Int :=
  let span := s[0]!
  let counts := [overlap (-span) span s[1]! s[2]!, overlap (-span) span s[3]! s[4]!, overlap (-span) span s[5]! s[6]!, overlap (-span) span s[7]! s[8]! + overlap (-span) span s[9]! s[10]!]
  counts.map fun shade => if shade > span then 1 else 0

end Survey
