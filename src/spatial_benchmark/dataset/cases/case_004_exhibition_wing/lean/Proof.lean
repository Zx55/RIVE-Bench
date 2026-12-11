import Spec

namespace ExhibitionWing

theorem uniqueIntegerStep (b : Band) (observed alternative : Int)
    (lo : 1000 * (observed - 1) < b.lo)
    (hi : b.hi < 1000 * (observed + 1))
    (fit : In b 1 (1000 * alternative)) : alternative = observed := by
  unfold In at fit
  omega

theorem transported (e : Seen) (w : World) (d : Int) (fit : FitsAt e d w)
    (steps : Bridge → Int)
    (lo : ∀ k, 1000 * (steps k - 1) < (e.step k).lo)
    (hi : ∀ k, (e.step k).hi < 1000 * (steps k + 1)) :
    In (recovered e steps) d (foyer w d) := by
  have lattice (k : Bridge) : w.steps k = steps k :=
    uniqueIntegerStep (e.step k) (steps k) (w.steps k) (lo k) (hi k) (fit.steps k)
  have s : shift w.steps = shift steps := by
    unfold shift
    rw [lattice .first, lattice .middle, lattice .last]
  have lower : d * max e.firstView.lo e.secondView.lo ≤ w.lamp := by
    by_cases h : e.firstView.lo ≤ e.secondView.lo
    · simpa [Int.max_eq_right h] using fit.second.1
    · have hh : e.secondView.lo ≤ e.firstView.lo := by omega
      simpa [Int.max_eq_left hh] using fit.first.1
  have upper : w.lamp ≤ d * min e.firstView.hi e.secondView.hi := by
    by_cases h : e.firstView.hi ≤ e.secondView.hi
    · simpa [Int.min_eq_left h] using fit.first.2
    · have hh : e.secondView.hi ≤ e.firstView.hi := by omega
      simpa [Int.min_eq_right hh] using fit.second.2
  unfold In foyer recovered
  rw [s]
  dsimp
  simp only [Int.mul_add]
  omega

theorem takeLeft (e : Seen) (w : World) (d : Int) (steps : Bridge → Int)
    (p : Pick) (positive : 0 < d) (fit : FitsAt e d w)
    (registered : In (recovered e steps) d (foyer w d))
    (clear : if e.toward p then (recovered e steps).hi < (e.mat p).lo
      else (e.mat p).hi < (recovered e steps).lo) :
    left w d p := by
  unfold left
  rw [fit.headings p]
  obtain ⟨mlo, mhi⟩ := fit.mats p
  obtain ⟨flo, fhi⟩ := registered
  cases h : e.toward p
  · simp only [h, Bool.false_eq_true, ↓reduceIte] at clear ⊢
    have sep := Int.mul_lt_mul_of_pos_left clear positive
    omega
  · simp only [h, ↓reduceIte] at clear ⊢
    have sep := Int.mul_lt_mul_of_pos_left clear positive
    omega

theorem excludeLeft (e : Seen) (w : World) (d : Int) (steps : Bridge → Int)
    (p : Pick) (positive : 0 < d) (fit : FitsAt e d w)
    (registered : In (recovered e steps) d (foyer w d))
    (clear : if e.toward p then (e.mat p).hi < (recovered e steps).lo
      else (recovered e steps).hi < (e.mat p).lo) :
    ¬ left w d p := by
  unfold left
  rw [fit.headings p]
  obtain ⟨mlo, mhi⟩ := fit.mats p
  obtain ⟨flo, fhi⟩ := registered
  cases h : e.toward p
  · simp only [h, Bool.false_eq_true, ↓reduceIte] at clear ⊢
    have sep := Int.mul_lt_mul_of_pos_left clear positive
    omega
  · simp only [h, ↓reduceIte] at clear ⊢
    have sep := Int.mul_lt_mul_of_pos_left clear positive
    omega

end ExhibitionWing
