import Spec

namespace ArtsCenter

theorem courseTransfer (e : Seen) (w : World) (h : Admits e w) : arrival w = recovered e := by
  unfold arrival recovered
  rw [h.approach, h.left, h.right, h.returnRun, h.branch]

theorem excludeBay (e : Seen) (w : World) (h : Admits e w) (b : Bay)
    (exclusion : ¬ In (e.floor b) (recovered e)) : ¬ reaches w b := by
  intro hit
  have check := h.floors b
  unfold reaches at hit
  rw [← hit, courseTransfer e w h] at check
  exact exclusion check

theorem register (e : Seen) (w : World) (h : Admits e w) (b : Bay)
    (exclusion : ∀ q, q ≠ b → ¬ In (e.floor q) (recovered e)) :
    reaches w b ∧ ∀ q, q ≠ b → ¬ reaches w q := by
  have rejected : ∀ q, q ≠ b → ¬ reaches w q := by
    intro q other
    exact excludeBay e w h q (exclusion q other)
  rcases h.reachesBay with ⟨q, reached⟩
  by_cases same : q = b
  · exact ⟨same ▸ reached, rejected⟩
  · exact False.elim (rejected q same reached)

theorem positive (e : Seen) (w : World) (h : Admits e w) (b : Bay) (p : Pick)
    (reached : reaches w b) (lower : (e.floor b).hi < (e.sill p).lo)
    (upper : (e.sill p).hi < (e.canopy b).lo) : accepts w p := by
  refine ⟨b, reached, ?_⟩
  have flo := h.floors b
  have cap := h.canopies b
  have sill := h.sills p
  unfold In at flo cap sill
  unfold within
  omega

theorem negativeHigh (e : Seen) (w : World) (h : Admits e w) (b : Bay) (p : Pick)
    (only : ∀ q, q ≠ b → ¬ reaches w q) (high : (e.canopy b).hi < (e.sill p).lo) : ¬ accepts w p := by
  rintro ⟨q, reach, test⟩
  by_cases same : q = b
  · subst q
    have cap := h.canopies b
    have sill := h.sills p
    unfold In at cap sill
    unfold within at test
    omega
  · exact only q same reach

theorem negativeLow (e : Seen) (w : World) (h : Admits e w) (b : Bay) (p : Pick)
    (only : ∀ q, q ≠ b → ¬ reaches w q) (low : (e.sill p).hi < (e.floor b).lo) : ¬ accepts w p := by
  rintro ⟨q, reach, test⟩
  by_cases same : q = b
  · subst q
    have flo := h.floors b
    have sill := h.sills p
    unfold In at flo sill
    unfold within at test
    omega
  · exact only q same reach

theorem exactExcluded (w : World) (b : Bay) (p : Pick)
    (only : ∀ q, q ≠ b → ¬ reaches w q) (fails : ¬ within w b p) : ¬ accepts w p := by
  rintro ⟨q, reach, test⟩
  by_cases same : q = b
  · subst q
    exact fails test
  · exact only q same reach

end ArtsCenter
