import SpatialProofs

open SpatialProofs

namespace Entryway

abbrev World := Point × Point

def admissible (eye target : PointBox) (world : World) : Prop :=
  eye.Contains world.1 ∧ target.Contains world.2

def clearRoute (windows : List Opening) (eye target : Point) : Prop :=
  ∀ y : Int, eye.y ≤ y → y ≤ target.y → ∃ w ∈ windows,
    w.depth.Contains y ∧ atPlane w.horizontal eye.x target.x eye.y target.y y ∧
    atPlane w.vertical eye.z target.z eye.y target.y y

def wallHit (wall : Opening) (world : World) : Prop :=
  let eye := world.1
  let target := world.2
  eye.y < 0 ∧ 0 < target.y ∧
    atPlane wall.horizontal eye.x target.x eye.y target.y 0 ∧
    atPlane wall.vertical eye.z target.z eye.y target.y 0

def clear (windows : List Opening) (wall : Opening) (world : World) : Prop :=
  clearRoute windows world.1 world.2 ∧ ¬ wallHit wall world

/-- Necessary conditions for obstruction beyond the doorway. -/
def possibleInteriorBlock (windows : List Opening) (wall : Opening) (world : World) : Prop :=
  ¬ wallHit wall world ∧ ¬ clear windows wall world

end Entryway
