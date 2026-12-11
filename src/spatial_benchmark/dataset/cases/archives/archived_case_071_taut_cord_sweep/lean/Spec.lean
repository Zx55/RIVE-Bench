import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def cordSide (length x y t : Int) : Int :=
  (length-t)*(t-x)-y*t

-- The concave quadratic has its minimum at a stop and its maximum at
-- either the clamped vertex or a stop. At an interior vertex compare
-- four times the maximum, keeping the half-integer parameter exact.
def reached (length lower upper x y : Int) : Int :=
  let q := length+x-y
  let lo := cordSide length x y lower
  let hi := cordSide length x y upper
  let nonnegativeMaximum :=
    if 2*lower ≤ q ∧ q ≤ 2*upper then 4*length*x ≤ q*q
    else 0 ≤ max lo hi
  if min lo hi ≤ 0 ∧ nonnegativeMaximum then 1 else 0

def verdicts (s : List Int) : List Int :=
  if s[3]! = 1 then
    (List.range 4).map fun i =>
      reached (s[0]!+s[1]!) s[0]! s[2]! s[4+2*i]! s[5+2*i]!
  else [0,0,0,0]

end Survey
