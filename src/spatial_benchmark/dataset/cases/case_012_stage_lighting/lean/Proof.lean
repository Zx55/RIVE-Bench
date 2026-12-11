import Spec

namespace LightingLab

open SpatialProofs (Interval)

theorem sweep (w : World) (p : Route) :
    Eligible w p ↔ CanRoll w p := by
  unfold Eligible CanRoll
  constructor
  · intro h
    refine ⟨longitudinal w p - (w.tray p).rear - 1, ?_, h.1, h.2.1, ?_, ?_⟩ <;> omega
  · rintro ⟨_, _, left, right, _, _⟩
    exact ⟨left, right, by omega⟩

theorem recoveredBox {b : Evidence} {w : World} (h : Admissible b w) :
    (xRange b).Contains w.x ∧ (yRange b).Contains w.y := by
  have hr := h.reflection
  have hs := h.shadow
  unfold Interval.Contains at hr hs
  simp only [xRange, yRange, Interval.Contains]
  omega

theorem components {b : Evidence} {w : World} (h : Admissible b w) (p : Route) :
    (lateralRange b p).Contains (lateral w p) ∧
      (longitudinalRange b p).Contains (longitudinal w p) := by
  unfold lateralRange longitudinalRange lateral longitudinal
  have box := recoveredBox h
  cases north p <;> simp_all

theorem succeeds {b : Evidence} {w : World} (h : Admissible b w) {p : Route}
    (fit : Accept b p) : Eligible w p := by
  have coords := components h p
  have rim := h.trays p
  unfold Accept at fit
  unfold TrayConsistent Interval.Contains at rim
  unfold Interval.Contains at coords
  unfold Eligible
  omega

theorem fails {b : Evidence} {w : World} (h : Admissible b w) {p : Route}
    (miss : Reject b p) : ¬ Eligible w p := by
  have coords := components h p
  have rim := h.trays p
  unfold Reject at miss
  unfold TrayConsistent Interval.Contains at rim
  unfold Interval.Contains at coords
  unfold Eligible
  omega

end LightingLab
