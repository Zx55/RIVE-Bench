import Spec

namespace Workshop

open SpatialProofs (Interval)

theorem recoveredRise {e : Evidence} {w : World} (h : Admissible e w) :
    rise w = 2 * travel w := by
  have motion := h.conserved
  simp [Conserved, h.two] at motion
  omega

theorem coveredInEveryCompletion {e : Evidence} {w : World} (h : Admissible e w)
    (p : Mark) (certified : Good e p) : Obstructed w p := by
  have motion := recoveredRise h
  have travelBand := h.travel
  have lowBand := h.low
  have highBand := h.high
  have leftBand := h.left
  have rightBand := h.right
  have aperture := h.radius
  have xBand := h.keeperX p
  have zBand := h.keeperZ p
  unfold Interval.Contains at travelBand lowBand highBand leftBand rightBand aperture xBand zBand
  unfold Good at certified
  unfold Obstructed
  omega

theorem clearInEveryCompletion {e : Evidence} {w : World} (h : Admissible e w)
    (p : Mark) (certified : Outside e p) : Clear w p := by
  have motion := recoveredRise h
  have travelBand := h.travel
  have lowBand := h.low
  have highBand := h.high
  have aperture := h.radius
  have zBand := h.keeperZ p
  unfold Interval.Contains at travelBand lowBand highBand aperture zBand
  unfold Outside at certified
  unfold Clear
  omega

theorem clearExcludesObstruction {w : World} {p : Mark} (h : Clear w p) :
    ¬ Obstructed w p := by
  unfold Clear at h
  unfold Obstructed
  omega

theorem lugOutsideEveryCompletion {e : Evidence} {w : World} (h : Admissible e w)
    (p : Mark) (certified : LugOutside e p) : LugClear w p := by
  have lug := h.lugLeft
  have hole := h.keeperX p
  have radius := h.radius
  unfold Interval.Contains at lug hole radius
  unfold LugOutside at certified
  unfold LugClear
  omega

end Workshop
