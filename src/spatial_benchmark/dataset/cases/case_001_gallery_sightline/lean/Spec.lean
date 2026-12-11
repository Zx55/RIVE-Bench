import SpatialProofs

open SpatialProofs

namespace GallerySightline

/-- Depth is the second coordinate. Lateral floor position is the first. -/
structure World where
  orange : Point
  blue : Point
  green : Point
  purple : Point
  target : Point
  blockers : List PointBox

abbrev optionA (w : World) : Prop := pathClear w.orange w.target w.blockers = true
abbrev optionB (w : World) : Prop := pathClear w.blue w.target w.blockers = true
abbrev optionC (w : World) : Prop := pathClear w.green w.target w.blockers = true
abbrev optionD (w : World) : Prop := pathClear w.purple w.target w.blockers = true

/-- Bounds from the west threshold, three return links, and the local rear offset. -/
structure Registration where
  origin : Interval
  west : Interval
  north : Interval
  east : Interval
  rear : Interval

def Registration.total (r : Registration) : Interval :=
  ⟨r.origin.lo + r.west.lo + r.north.lo + r.east.lo + r.rear.lo,
    r.origin.hi + r.west.hi + r.north.hi + r.east.hi + r.rear.hi⟩

/-- A surveyed aperture or free volume demands clearance over its whole depth. -/
def FollowsRegion (opening : Opening) (eye target : Point) : Prop :=
  ∀ d : Int, opening.depth.Contains d →
    atPlane opening.horizontal eye.x target.x eye.y target.y d ∧
    atPlane opening.vertical eye.z target.z eye.y target.y d

/-- All depths along a physical path have a visually supported clear region. -/
def SurveyedPath (sections : List Opening) (eye target : Point) : Prop :=
  ∀ d : Int, eye.y ≤ d → d ≤ target.y →
    ∃ region ∈ sections, region.depth.Contains d ∧
      atPlane region.horizontal eye.x target.x eye.y target.y d ∧
      atPlane region.vertical eye.z target.z eye.y target.y d

end GallerySightline
