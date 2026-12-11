import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed


def clear (a b h j t : Int) : Int :=
  if 4*a < 3*h+j ∧ 5*a+3*b < 8*j ∧ 6*b < j+5*t then 1 else 0

def verdicts (s : List Int) : List Int :=
  let f (i : Nat) := clear s[i]! s[i+1]! s[0]! s[1]! s[2]!
  [f 3, f 5, f 7, f 9]

end Survey
