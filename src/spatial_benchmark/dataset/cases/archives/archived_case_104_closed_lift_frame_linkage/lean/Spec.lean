import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def inside (lo hi x : Int) : Bool := decide (lo < x ∧ x < hi)

def threaded (lo hi left right : Int) : Bool := inside lo hi left != inside lo hi right

def verdicts (s : List Int) : List Int :=
  let l := if s[0]! == 0 then 2 else 5
  let r := if s[0]! == 0 then 7 else 10
  [(7,8), (1,2), (3,4), (5,6)].map fun (i,j) => if threaded l r s[i]! s[j]! then 1 else 0

end Survey
