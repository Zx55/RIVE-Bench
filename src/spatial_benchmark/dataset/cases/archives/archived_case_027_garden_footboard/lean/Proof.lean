import Spec

namespace Footboard

theorem preservedOnPath {walks : Site → Site → Bool} {a b : Site} (path : Path walks a b)
    (inside : Site → Bool)
    (closed : ∀ i j, walks i j = true → inside i = true → inside j = true)
    (start : inside a = true) : inside b = true := by
  induction path with
  | refl atSite => exact start
  | step edge more ih => exact ih (closed _ _ edge start)

theorem noPathAcrossCut {w : World} {site : Site} (inside : Site → Bool)
    (closed : ∀ i j, Edge w i j = true → inside i = true → inside j = true)
    (start : inside .shed = true) (outside : inside site = false) :
    ¬ Path (Edge w) .shed site := by
  intro path
  have term := preservedOnPath path inside closed start
  rw [outside] at term
  contradiction

theorem graphFromObservations {e : Observation} {candidate actual : World}
    (h : Admits e actual) (c : Admits e candidate)
    (unique : ∀ b, e.visibleMarks b = e.reference → b = candidate.removing) :
    Edge actual = Edge candidate := by
  have board := unique actual.removing h.2.1
  have arbor := h.2.2.1.trans c.2.2.1.symm
  have stub := h.2.2.2.trans c.2.2.2.symm
  funext x y
  simp only [Edge, board, arbor, stub]

end Footboard
