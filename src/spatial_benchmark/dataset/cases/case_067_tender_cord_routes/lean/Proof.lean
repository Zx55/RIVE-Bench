import Spec

namespace TenderRoutes

theorem inverseMatch {a b : Turn} : a = opposite b ↔ b = opposite a := by
  cases a <;> cases b <;> decide

theorem stepReduced (s : Word) (t : Turn) (r : reduced s) :
    reduced (step s t) := by
  cases s with
  | nil => simp [step, reduced]
  | cons a tail =>
    by_cases eq : a = opposite t
    · simp only [step, eq, if_true]
      cases tail with
      | nil => simp [reduced]
      | cons b rest => exact r.2
    · have reverse : t ≠ opposite a := fun h => eq (inverseMatch.mpr h)
      simp only [step, eq, if_false]
      exact ⟨reverse,r⟩

theorem foldReduced (read stack : Word) (r : reduced stack) :
    reduced (read.foldl step stack) := by
  induction read generalizing stack with
  | nil => exact r
  | cons a s ih =>
    exact ih (step stack a) (stepReduced stack a r)

theorem cancelsAfterReduced (s : Word) (t : Turn) (r : reduced s) :
    step (step s t) (opposite t) = s := by
  cases s with
  | nil => simp [step]
  | cons a tail =>
    by_cases eq : a = opposite t
    · simp only [step, eq, if_true]
      cases tail with
      | nil => rfl
      | cons b rest =>
        have different : b ≠ t := by
          intro h
          have prior := r.1
          apply prior
          rw [h, eq]
        simp [step, different]
    · simp [step, eq]

theorem insertionInvariant (earlier suffix : Word) (t : Turn) :
    normalized (earlier ++ t :: opposite t :: suffix) = normalized (earlier ++ suffix) := by
  simp only [normalized, List.foldl_append, List.foldl_cons]
  rw [cancelsAfterReduced (earlier.foldl step []) t (foldReduced earlier [] True.intro)]

theorem deformationInvariant {a b : Word} (m : Moves a b) :
    normalized a = normalized b := by
  induction m with
  | stay => rfl
  | erase pre post t => exact insertionInvariant pre post t
  | insert pre post t => exact (insertionInvariant pre post t).symm
  | compose first second h1 h2 => exact h1.trans h2

theorem traceAgrees {e : Chart} {w : World} (h : Observes e w) (i : Fin 4) :
    tracing w.chart i = tracing e i := by
  unfold tracing entries advance
  simp only [h.1, h.2]

theorem guaranteedStraight {e : Chart} {w : World} {i : Fin 4}
    (h : Observes e w) (witness : Moves (tracing e i) []) : Straight w i := by
  unfold Straight
  rw [traceAgrees h i]
  exact witness

theorem guaranteedTrapped {e : Chart} {w : World} {i : Fin 4}
    (h : Observes e w) (guard : normalized (tracing e i) ≠ []) :
    ¬ Straight w i := by
  intro route
  apply guard
  have t := deformationInvariant route
  rw [traceAgrees h i] at t
  exact t

end TenderRoutes
