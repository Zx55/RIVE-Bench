import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def crossingSquare (r : List Int) (i height : Nat) : Int :=
  let dy := r[0]! - r[3+3*i]!
  let dz := r[height]! - r[4+3*i]!
  dy * dy + dz * dz

def signedIntersections (r : List Int) (i : Nat) : Int :=
  let size := r[5+3*i]!
  (if crossingSquare r i 1 < size * size then 1 else 0) -
    (if crossingSquare r i 2 < size * size then 1 else 0)

def verdicts (r : List Int) : List Int :=
  (List.range 4).map fun i => if signedIntersections r i ≠ 0 then 1 else 0

/-- Convexity of squared distance along the vertical end return puts every
return point inside the disk when both parallel branch points are inside. -/
def canSlideLengthwise (r : List Int) (i : Nat) : Prop :=
  let reduced := r[5+3*i]! - 11
  0 < reduced ∧ crossingSquare r i 1 < reduced*reduced ∧ crossingSquare r i 2 < reduced*reduced

/-- Both chord locations remain outside the hoop as lateral distance from the
cord plane monotonically increases on the separating translation. -/
def canSlideLaterally (r : List Int) (i : Nat) : Prop :=
  let widened := r[5+3*i]! + 11
  widened*widened < crossingSquare r i 1 ∧ widened*widened < crossingSquare r i 2

end Survey
