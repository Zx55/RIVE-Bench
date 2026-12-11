import Spec

namespace CafeRail
open SpatialProofs

theorem insideOfBands (e : Evidence) (w : PhotoWorld) (t : Mark) (h : Admits e w)
    (margin : (e.far t).hi < 0) : option w t := by
  have upper := (h t).2.2
  exact Or.inl (by omega)

theorem outsideOfBands (e : Evidence) (w : PhotoWorld) (t : Mark) (h : Admits e w)
    (margin : 0 < (e.near t).lo) : option w t := by
  have lower := (h t).1.1
  exact Or.inr (by omega)

theorem crossingOfBands (e : Evidence) (w : PhotoWorld) (t : Mark) (h : Admits e w)
    (near : (e.near t).hi < 0) (far : 0 < (e.far t).lo) :
    ¬ option w t := by
  intro hit
  have atNear := (h t).1.2
  have atFar := (h t).2.1
  cases hit <;> omega

end CafeRail
