import Spec

namespace MarketRoof

open SpatialProofs

theorem fullTop {w : World} {k : Site} (h : Fits w k)
    (up : 0 ≤ w.rising.rate) (down : 0 ≤ w.falling.rate) {x : Int}
    (left : (w.rack k).left ≤ x) (right : x ≤ (w.rack k).right) :
    12000 * (w.rack k).height < riseAt w x ∧ 12000 * (w.rack k).height < fallAt w x := by
  have a := Int.mul_le_mul_of_nonneg_left left up
  have delta : 4800 - (w.rack k).right ≤ 4800 - x := by omega
  have b := Int.mul_le_mul_of_nonneg_left delta down
  obtain ⟨l, r⟩ := h
  unfold riseAt fallAt at *
  omega

private theorem product {s x : Int} {sb xb : Interval}
    (rate : sb.Contains s) (coordinate : xb.Contains x)
    (s0 : 0 ≤ sb.lo) (x0 : 0 ≤ xb.lo) :
    sb.lo * xb.lo ≤ s*x ∧ s*x ≤ sb.hi * xb.hi := by
  have sNonneg : 0 ≤ s := Int.le_trans s0 rate.1
  have xNonneg : 0 ≤ x := Int.le_trans x0 coordinate.1
  have upperS : 0 ≤ sb.hi := Int.le_trans sNonneg rate.2
  exact ⟨Int.le_trans (Int.mul_le_mul_of_nonneg_left coordinate.1 s0)
      (Int.mul_le_mul_of_nonneg_right rate.1 xNonneg),
    Int.le_trans (Int.mul_le_mul_of_nonneg_right rate.2 xNonneg)
      (Int.mul_le_mul_of_nonneg_left coordinate.2 upperS)⟩

theorem riseFits {e : Observation} {w : World} {k : Site}
    (seen : Admits e w) (sign : slopePositive e k) :
    (riseBand e k).Contains (riseAt w (w.rack k).left) := by
  have ⟨low, high⟩ := product seen.1.2 (seen.2.2.2 k).1 sign.1 sign.2.2.1
  have a := seen.1.1.1
  have b := seen.1.1.2
  unfold Interval.Contains riseBand riseAt
  simp only
  omega

theorem fallFits {e : Observation} {w : World} {k : Site}
    (seen : Admits e w) (sign : slopePositive e k) :
    (fallBand e k).Contains (fallAt w (w.rack k).right) := by
  let reflected : Interval := ⟨4800 - (e.rack k).right.hi, 4800 - (e.rack k).right.lo⟩
  have xInside : reflected.Contains (4800 - (w.rack k).right) := by
    have left := (seen.2.2.2 k).2.1
    have right := (seen.2.2.2 k).2.2
    unfold Interval.Contains reflected
    simp only
    omega
  have xnonneg : 0 ≤ reflected.lo := by
    have h := sign.2.2.2
    change 0 ≤ 4800 - (e.rack k).right.hi
    omega
  have ⟨low, high⟩ := product seen.2.1.2 xInside sign.2.1 xnonneg
  have a := seen.2.1.1.1
  have b := seen.2.1.1.2
  unfold Interval.Contains fallBand fallAt
  unfold reflected at low high
  simp only at low high ⊢
  omega

theorem fitsFromBounds {e : Observation} {w : World} {k : Site}
    (seen : Admits e w) (sign : slopePositive e k)
    (left : 12000 * (e.rack k).height.hi < (riseBand e k).lo)
    (right : 12000 * (e.rack k).height.hi < (fallBand e k).lo) : Fits w k := by
  have height := (seen.2.2.1 k).2
  have lo := (riseFits seen sign).1
  have hi := (fallFits seen sign).1
  unfold Fits
  omega

theorem rejectOnLeft {e : Observation} {w : World} {k : Site}
    (seen : Admits e w) (sign : slopePositive e k)
    (obstruction : (riseBand e k).hi < 12000 * (e.rack k).height.lo) : ¬ Fits w k := by
  have height := (seen.2.2.1 k).1
  have maximum := (riseFits seen sign).2
  intro pass
  have hit := pass.1
  omega

theorem rejectOnRight {e : Observation} {w : World} {k : Site}
    (seen : Admits e w) (sign : slopePositive e k)
    (obstruction : (fallBand e k).hi < 12000 * (e.rack k).height.lo) : ¬ Fits w k := by
  have height := (seen.2.2.1 k).1
  have maximum := (fallFits seen sign).2
  intro pass
  have hit := pass.2
  omega

end MarketRoof
