import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

-- The two shoes have constant squared separation. A fixed affine combination
-- of their coordinates has a unique positive-branch height at each admitted x.
def crosses (a b x lower upper : Int) : Int :=
  let h := b*b*(a*a-x*x)
  if x ≤ a ∧ lower*lower*a*a ≤ h ∧ h ≤ upper*upper*a*a then 1 else 0

def verdicts (s : List Int) : List Int :=
  let near := 4*s[1]!
  let far := 4*(s[0]!-s[1]!)
  let (a,b) := if s[2]! = 0 then (far, near) else (near, far)
  (List.range 4).map fun j =>
    let k := 3+3*j
    crosses a b s[k]! s[k+1]! s[k+2]!

end Survey
