import Spec

namespace StoneYard

theorem sign_agrees {h c : Int × Int} {unit H C : Int}
    (scale : 0 < unit) (hh : bounds h unit H) (cc : bounds c unit C)
    (sign : c.2 < h.1 ∨ h.2 ≤ c.1) :
    (C < H) ↔ (c.2 < h.1) := by
  unfold bounds at hh cc
  rcases sign with low | high
  · have gap := Int.mul_lt_mul_of_pos_right low scale
    exact iff_of_true (by omega) low
  · have mul := Int.mul_le_mul_of_nonneg_right high (Int.le_of_lt scale)
    have inv : H ≤ C := by omega
    have notlow : ¬ c.2 < h.1 := by
      intro contrary
      have gap := Int.mul_lt_mul_of_pos_right contrary scale
      omega
    exact iff_of_false (Int.not_lt.mpr inv) notlow

theorem sameNetwork {r : Readings} {w : World} (h : Admits r w) (g : stable r) :
    actual w = inferred r := by
  rcases h with ⟨u, f, s, m, c, _⟩
  unfold actual inferred
  rw [f,s]
  congr
  funext t
  have eq := sign_agrees u m (c t) (g.2 t)
  by_cases yes : w.height.crest t < w.height.head
  · simp [yes, eq.mp yes]
  · have no : ¬ (r.height.crest t).2 < r.height.head.1 := fun accepted => yes (eq.mpr accepted)
    simp [yes, no]

theorem roomAboveHead {r : Readings} {w : World} (h : Admits r w) (g : stable r) :
    w.height.head < w.height.rim := by
  have guard := Int.mul_lt_mul_of_pos_right g.1 h.1
  have a := h.2.2.2.1
  have b := h.2.2.2.2.2
  unfold bounds at a b
  omega

theorem sameAnswer {r : Readings} {w : World} {b : Board} (h : Admits r w) (g : stable r) :
    answer w b ↔ target (inferred r) b := by
  unfold answer
  rw [sameNetwork h g]

theorem everyBay (c : Bay) : c ∈ List.finRange 5 := by
  have h : c.val < (List.finRange 5).length := by simpa using c.isLt
  apply List.mem_of_getElem (i:=c.val) (h:=h)
  rw [List.getElem_finRange]
  apply Fin.ext
  rfl

theorem notReached {n : Network} {b : Board} {zone : Bay → Bool} {dest : Bay}
    (a : zone n.feed = true) (f : zone dest = false)
    (cl : closedCheck n b zone = true) : ¬ Reach n b dest := by
  have escape : ∀ u v, zone u = true → adjacent n b u v = true → zone v = true := by
    intro u v hu hn
    have cu := (List.all_eq_true.mp cl) u (everyBay u)
    have cv := (List.all_eq_true.mp cu) v (everyBay v)
    simpa [hu,hn] using cv
  have stay : ∀ {i}, Reach n b i → zone i = true := by
    intro i hr
    induction hr with
    | fed => exact a
    | @pass u v _ ha ih => exact escape u v ih ha
  intro w
  have yes := stay w
  rw [f] at yes
  contradiction

end StoneYard
