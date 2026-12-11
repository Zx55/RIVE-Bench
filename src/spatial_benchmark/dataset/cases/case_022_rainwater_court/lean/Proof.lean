import Spec

namespace RainwaterCourt

open SpatialProofs (Interval)

theorem disjoint_sources (routes : Routes) : Supplies routes false ≠ Supplies routes true := by
  rcases routes with ⟨a,b,c⟩
  cases a <;> cases b <;> cases c <;> decide

theorem equal_head_gives_transfer {w : World} {r : Bool} (h : Balanced w r) :
    w.surface r = w.source (Supplies w.routes r) + (w.upperDatum - w.lowerDatum) := by
  unfold Balanced at h
  omega

theorem transfer_all {e : Evidence} {w : World} {d : Int} (h : Admits e w d) (r : Bool) :
    (e.sources (Supplies e.routes r)).lo * d + e.delta.lo * d ≤ w.surface r ∧
      w.surface r ≤ (e.sources (Supplies e.routes r)).hi * d + e.delta.hi * d := by
  have source := h.source (Supplies e.routes r)
  have datum := h.difference
  have water := equal_head_gives_transfer (h.pressure r)
  rw [h.route] at water
  unfold ScaledContains at source datum
  omega

theorem accepts {e : Evidence} {w : World} {d : Int} (h : Admits e w d) (p : Mouth)
    (above : GuaranteedWaterOver e p) : WholeBelow w p := by
  have water := (transfer_all h (Receiver p)).1
  have rim := (h.rim p).2
  have raised := Int.mul_lt_mul_of_pos_right above h.positive
  rw [Int.add_mul] at raised
  unfold WholeBelow
  omega

theorem excludes {e : Evidence} {w : World} {d : Int} (h : Admits e w d) (p : Mouth)
    (above : GuaranteedRimOutside e p) : ¬ WholeBelow w p := by
  have water := (transfer_all h (Receiver p)).2
  have rim := (h.rim p).1
  have raised := Int.mul_le_mul_of_nonneg_right above (Int.le_of_lt h.positive)
  rw [Int.add_mul] at raised
  unfold WholeBelow
  omega

end RainwaterCourt
