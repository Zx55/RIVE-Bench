import Spec

namespace GinkgoTrellis
open SpatialProofs

theorem Finding.verdict
    (f : Finding) (w : PhotoWorld) (arch bench : Mark) (bed : BedId)
    (check : f.checked) (fit : f.fits w arch bench bed) :
    intersects w arch bench bed ↔ f.blocked = true := by
  cases f with
  | left routeX bedX bedY =>
      constructor
      · rintro ⟨x, y, r, b⟩
        have routeBound := fit.1 x y r (fit.2 x y b).1
        have bound := strictlySeparated routeBound (fit.2 x y b).2 check
        omega
      · intro h
        cases h
  | right routeX bedX bedY =>
      constructor
      · rintro ⟨x, y, r, b⟩
        have routeBound := fit.1 x y r (fit.2 x y b).1
        have bound := strictlySeparated (fit.2 x y b).2 routeBound check
        omega
      · intro h
        cases h
  | hit row routeX innerX =>
      constructor
      · intro _
        rfl
      · intro _
        obtain ⟨x, r, h⟩ := fit.1
        have lower := h.1
        have upper := h.2
        have cLow : innerX.lo ≤ routeX.lo := check.1
        have cHigh : routeX.hi ≤ innerX.hi := check.2
        have inInner : innerX.Contains x := ⟨by omega, by omega⟩
        exact ⟨x, row, r, fit.2 x inInner⟩

theorem fromPhotos
    (e : Evidence) (w : PhotoWorld) (b : Mark) (h : Admits e w)
    (unique : ∀ a, pairMatches e a → a = e.measuredArch)
    (checkedWest : (e.findings b .west).checked)
    (checkedEast : (e.findings b .east).checked) :
    photoOption w b ↔ supported e b := by
  obtain ⟨pots, left, right, seen⟩ := h
  rw [pots] at left right
  have active := unique w.active ⟨left, right⟩
  have west := (e.findings b .west).verdict w e.measuredArch b .west checkedWest (seen b .west)
  have east := (e.findings b .east).verdict w e.measuredArch b .east checkedEast (seen b .east)
  unfold photoOption supported
  rw [active, west, east]
  cases (e.findings b .west).blocked <;>
    cases (e.findings b .east).blocked <;> simp

end GinkgoTrellis
