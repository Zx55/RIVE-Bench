import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def supportCorner (s : List Int) (index : Nat) : Int × Int :=
  let heading := (s[9+index]! - (if s[8]! < 0 then 1 else 0)) % 4
  if heading = 0 then (s[0]!, -s[3]!)
  else if heading = 1 then (-s[1]!, -s[3]!)
  else if heading = 2 then (-s[1]!, s[2]!)
  else (s[0]!, s[2]!)

-- The fixed corner's support over its quadrant is attained at the
-- interior unit direction parallel to the corner, giving squared norm.
def safe (s : List Int) (index : Nat) : Int :=
  let (u, v) := supportCorner s index
  let gap := s[4+index]!
  if 16 * (u*u + v*v) < gap*gap then 1 else 0

def verdicts (s : List Int) : List Int :=
  (List.range 4).map (safe s)

end Survey
