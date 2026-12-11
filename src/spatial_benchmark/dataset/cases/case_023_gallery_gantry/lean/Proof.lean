import Spec

namespace GalleryRail

theorem sqNeg (x : Int) : sq (-x) = sq x := Int.neg_mul_neg x x

theorem sqNonneg (x : Int) : 0 ≤ sq x := by
  by_cases nonnegative : 0 ≤ x
  · exact Int.mul_nonneg nonnegative nonnegative
  · have h : 0 ≤ -x := by omega
    simpa only [sqNeg] using (show 0 ≤ sq (-x) from Int.mul_nonneg h h)

theorem sqFromAbs {value limit : Int} (lower : -limit ≤ value) (upper : value ≤ limit) :
    sq value ≤ sq limit := by
  by_cases nonnegative : 0 ≤ value
  · exact Int.mul_self_le_mul_self nonnegative upper
  · have h : 0 ≤ -value := by omega
    have hu : -value ≤ limit := by omega
    simpa only [sqNeg] using (show sq (-value) ≤ sq limit from Int.mul_self_le_mul_self h hu)

theorem acceptRange {headX x depth length maxX maxY minL : Int}
    (xl : -maxX ≤ headX - x) (xu : headX - x ≤ maxX)
    (y0 : 0 ≤ depth) (yu : depth ≤ maxY) (l0 : 0 ≤ minL) (ll : minL ≤ length)
    (compare : sq maxX + sq maxY ≤ sq minL) :
    Reach headX x depth length :=
  Int.le_trans (Int.add_le_add (sqFromAbs xl xu) (Int.mul_self_le_mul_self y0 yu))
    (Int.le_trans compare (Int.mul_self_le_mul_self l0 ll))

theorem rejectRange {headX x depth length minX minY maxL : Int}
    (xl : sq minX ≤ sq (headX - x))
    (y0 : 0 ≤ minY) (yl : minY ≤ depth)
    (l0 : 0 ≤ length) (lu : length ≤ maxL)
    (compare : sq maxL < sq minX + sq minY) :
    ¬ Reach headX x depth length := by
  have cable := Int.mul_self_le_mul_self l0 lu
  have distance := Int.add_le_add xl (Int.mul_self_le_mul_self y0 yl)
  intro short
  have contradiction : sq minX + sq minY ≤ sq maxL := Int.le_trans distance (Int.le_trans short cable)
  omega

end GalleryRail
