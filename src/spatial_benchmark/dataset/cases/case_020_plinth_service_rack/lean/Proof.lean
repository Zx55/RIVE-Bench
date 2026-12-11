import Spec

namespace PlinthRack
open SpatialProofs (Interval)

theorem seesFit {e : FitReading} {w : World} {option : Nat}
    (h : FitAdmissible e w option) (sep : e.mismatch2.hi ≤ e.clearance2.lo) :
    Seats w option := by
  rcases h with ⟨d, actual, hd, hc, depths⟩
  unfold Interval.Contains at hd hc
  have fit : d ≤ w.radialClearance2 := by omega
  simp [Seats, actual, fit, depths]

theorem seesMiss {e : FitReading} {w : World} {option : Nat}
    (h : FitAdmissible e w option) (sep : e.clearance2.hi < e.mismatch2.lo) :
    ¬ Seats w option := by
  rcases h with ⟨d, actual, hd, hc, _depths⟩
  unfold Interval.Contains at hd hc
  have miss : ¬ d ≤ w.radialClearance2 := by omega
  simp [Seats, actual, miss]

end PlinthRack
