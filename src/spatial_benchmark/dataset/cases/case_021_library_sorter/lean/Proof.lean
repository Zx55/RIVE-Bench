import Spec

namespace LibrarySorter

open SpatialProofs (Interval)

theorem middleOfEmptyViews {e : Evidence} {w : World}
    (h : Admissible e w) (eastEmpty : e.eastShowsTab = false)
    (westEmpty : e.westShowsTab = false) : w.site = .middle := by
  cases parked : w.site with
  | near => have conflict := h.nearWouldShow parked; simp [eastEmpty] at conflict
  | middle => rfl
  | far => have conflict := h.farWouldShow parked; simp [westEmpty] at conflict

theorem confirmsCatch {e : Evidence} {w : World} {c : Choice}
    (h : Admissible e w) (eastEmpty : e.eastShowsTab = false)
    (westEmpty : e.westShowsTab = false)
    (fit : SourceCatches e c) : catches w c := by
  have xBounds := h.middleX (middleOfEmptyViews h eastEmpty westEmpty)
  have yBounds := h.lineY
  have edges := h.observedMouth c
  unfold SourceCatches at fit
  unfold MouthFits Interval.Contains at edges
  unfold Interval.Contains at xBounds yBounds
  unfold catches
  omega

theorem confirmsMiss {e : Evidence} {w : World} {c : Choice}
    (h : Admissible e w) (eastEmpty : e.eastShowsTab = false)
    (westEmpty : e.westShowsTab = false)
    (miss : SourceMisses e c) : ¬ catches w c := by
  have xBounds := h.middleX (middleOfEmptyViews h eastEmpty westEmpty)
  have edges := h.observedMouth c
  unfold SourceMisses at miss
  unfold MouthFits Interval.Contains at edges
  unfold Interval.Contains at xBounds
  unfold catches
  omega

end LibrarySorter
