import Spec

namespace InstrumentRoutes

theorem inside_from_measurement {e : SurveyEvidence} {s : SurveyWorld}
    (hs : e.admits s) {p : ProbePick}
    (h : insideAll (e.pad (e.travel.kitAt (!p.west))) (e.probe p)) : s.contact p := by
  obtain ⟨route, pads, probes⟩ := hs
  have hp := pads (e.travel.kitAt (!p.west))
  have hq := probes p
  unfold SurveyWorld.contact
  rw [route] at hq ⊢
  simp [insideAll, PadReading.matches, ProbeReading.matches,
    AxisBand.contains, PadFootprint.contacts] at h hp hq ⊢
  omega

theorem outside_from_measurement {e : SurveyEvidence} {s : SurveyWorld}
    (hs : e.admits s) {p : ProbePick}
    (h : outsideAll (e.pad (e.travel.kitAt (!p.west))) (e.probe p)) : ¬ s.contact p := by
  obtain ⟨route, pads, probes⟩ := hs
  have hp := pads (e.travel.kitAt (!p.west))
  have hq := probes p
  unfold SurveyWorld.contact
  rw [route] at hq ⊢
  simp [outsideAll, PadReading.matches, ProbeReading.matches,
    AxisBand.contains, PadFootprint.contacts] at h hp hq ⊢
  omega

end InstrumentRoutes
