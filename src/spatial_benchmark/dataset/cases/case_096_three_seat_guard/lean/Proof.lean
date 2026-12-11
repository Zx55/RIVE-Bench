import Spec

namespace ThreeSeat

-- A positively sloping affine lower face has its minimum at the low swept corner.
theorem affineFloorCorner {dx dy riseX riseY scaledGap : Int}
    (hx : 0 ≤ dx) (hy : 0 ≤ dy) (sx : 0 ≤ riseX) (sy : 0 ≤ riseY)
    (gap : 0 < scaledGap) : 0 < scaledGap + riseX * dx + riseY * dy := by
  have posX := Int.mul_nonneg sx hx
  have posY := Int.mul_nonneg sy hy
  omega

-- At a fraction i/n of a straight guide segment, linear interpolation of
-- the two endpoint margins preserves clearance.
theorem affineGuideSegment {i n entry exit : Int}
    (before : 0 ≤ i) (after : i ≤ n) (span : 0 < n)
    (first : 0 < entry) (last : 0 < exit) :
    0 < (n - i) * entry + i * exit := by
  by_cases atEntry : i = 0
  · subst i
    simpa using Int.mul_pos span first
  · have right := Int.mul_pos (by omega : 0 < i) last
    have left := Int.mul_nonneg (by omega : 0 ≤ n - i) (by omega : 0 ≤ entry)
    omega

end ThreeSeat
