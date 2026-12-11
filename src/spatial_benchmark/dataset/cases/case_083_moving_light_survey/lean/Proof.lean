import Spec

namespace MovingLight

theorem horizontalRayIntersection {wall l h p q x y : Int}
    (lineA : wall * (y - l) = x * (p - l))
    (lineB : wall * (y - h) = x * (q - h)) :
    wall * (h - l) = x * (h - l + p - q) := by
  simp only [Int.mul_sub, Int.mul_add] at *
  omega

end MovingLight
