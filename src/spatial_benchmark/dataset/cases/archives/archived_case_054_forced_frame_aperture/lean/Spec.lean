import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

/- The two physical faces are at X = 73/25 and X = 77/25. The
   ray coordinate is affine in depth, so the extremes in the slab occur
   at the faces. Work with the common positive denominator. -/
def fitsFace (center : Bool) (s : List Int) (i : Nat) (depth25 : Int) : Bool :=
  let seat := s[24]!
  let denom := 150 * (9 - seat)
  let coord (near far j : Nat) :=
    let n := s[near]!
    let f := s[far]!
    n * denom + (depth25 - 75) * (f - n) * (9 - seat) +
      6 * (depth25 - 25 * seat) * (s[j]! - f)
  let fits (low high a b : Int) :=
    if center then decide (2 * denom * low < a + b ∧ a + b < 2 * denom * high)
    else decide (denom * low < a ∧ b < denom * high)
  fits s[4]! s[5]! (coord 0 2 i) (coord 0 2 (i + 1)) &&
    fits s[6]! s[7]! (coord 1 3 (i + 2)) (coord 1 3 (i + 3))

def verdictsFor (center : Bool) (s : List Int) : List Int :=
  [8, 12, 16, 20].map fun i =>
    if fitsFace center s i 73 && fitsFace center s i 77 then 1 else 0

def verdicts (s : List Int) : List Int := verdictsFor false s

end Survey
