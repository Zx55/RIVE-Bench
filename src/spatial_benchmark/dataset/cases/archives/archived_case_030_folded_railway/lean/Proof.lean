import Spec

namespace FoldedRailway

open SpatialProofs

theorem foldedHeadings (w e : Int) :
    crossTerm w e = w + e ∧ dotTerm w e = 1000000 - w * e := by
  simp [crossTerm, dotTerm, worldSlope, Int.mul_neg, Int.sub_eq_add_neg]

private theorem pairSeen {obs : Observation} {w : World} {k : Option}
    (h : Admits obs w) :
    TipSeen (wordPair obs k).1 (wordPair w k).1 ∧
    TipSeen (wordPair obs k).2 (wordPair w k).2 := by
  have key : obs.swapWestNames = w.swapWestNames := h.2.2
  refine ⟨?_, h.2.1 (eastLane k)⟩
  unfold wordPair
  simpa only [key] using h.1 (westLane w.swapWestNames k)

theorem fitsFromBounds {obs : Observation} {w : World} {k : Option}
    (h : Admits obs w)
    (p : PositionFits (wordPair obs k).1.lateral (wordPair obs k).2.lateral)
    (d : DirectionFits (wordPair obs k).1.localSlope (wordPair obs k).2.localSlope) :
    Fits w k := by
  obtain ⟨⟨⟨wl, wh⟩, ⟨wsl, wsh⟩⟩, ⟨⟨el, eh⟩, ⟨esl, esh⟩⟩⟩ := pairSeen (k := k) h
  obtain ⟨low, high⟩ := p
  obtain ⟨wp, en, crossLo, crossHi⟩ := d
  have westNonneg : 0 ≤ (wordPair w k).1.localSlope := Int.le_trans wp wsl
  have eastNonpos : (wordPair w k).2.localSlope ≤ 0 := Int.le_trans esh en
  have prod := Int.mul_nonpos_of_nonneg_of_nonpos westNonneg eastNonpos
  have ⟨cross, dot⟩ := foldedHeadings (wordPair w k).1.localSlope (wordPair w k).2.localSlope
  change Aligned (wordPair w k).1.lateral (wordPair w k).2.lateral ∧
      SmoothEnough (wordPair w k).1.localSlope (wordPair w k).2.localSlope
  unfold Aligned SmoothEnough
  rw [cross, dot]
  omega

theorem missFromBounds {obs : Observation} {w : World} {k : Option}
    (h : Admits obs w)
    (p : PositionMisses (wordPair obs k).1.lateral (wordPair obs k).2.lateral) :
    ¬ Fits w k := by
  obtain ⟨⟨⟨wl, wh⟩, _⟩, ⟨⟨el, eh⟩, _⟩⟩ := pairSeen (k := k) h
  intro fit
  have joined : Aligned (wordPair w k).1.lateral (wordPair w k).2.lateral := fit.1
  obtain ⟨lo, hi⟩ := joined
  cases p with
  | inl p => omega
  | inr p => omega

theorem kinkFromBounds {obs : Observation} {w : World} {k : Option}
    (h : Admits obs w)
    (d : DirectionKinks (wordPair obs k).1.localSlope (wordPair obs k).2.localSlope) :
    ¬ Fits w k := by
  obtain ⟨⟨_, ⟨wsl, _⟩⟩, ⟨_, ⟨esl, _⟩⟩⟩ := pairSeen (k := k) h
  obtain ⟨wp, ep, turn⟩ := d
  have westNonneg : 0 ≤ (wordPair w k).1.localSlope := Int.le_trans wp wsl
  have eastNonneg : 0 ≤ (wordPair w k).2.localSlope := Int.le_trans ep esl
  have prod := Int.mul_nonneg westNonneg eastNonneg
  have ⟨cross, dot⟩ := foldedHeadings (wordPair w k).1.localSlope (wordPair w k).2.localSlope
  have enough : 177 ≤ (wordPair w k).1.localSlope + (wordPair w k).2.localSlope := by omega
  have crossBig : 177 ≤ crossTerm (wordPair w k).1.localSlope (wordPair w k).2.localSlope := by
    simpa only [cross] using enough
  have dotSmall : dotTerm (wordPair w k).1.localSlope (wordPair w k).2.localSlope ≤ 1000000 := by
    rw [dot]
    omega
  intro fit
  have smooth : SmoothEnough (wordPair w k).1.localSlope (wordPair w k).2.localSlope := fit.2
  have legal := smooth.2.2
  omega

end FoldedRailway
