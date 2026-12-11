import Spec

namespace Canopy

theorem fullDisk (turn count : Nat) (ht : 0 < turn) :
    DiskCover turn count ↔ count = turn := by
  constructor
  · rintro ⟨_, one, all⟩
    have upper : count ≤ turn := by
      by_cases higher : turn < count
      · have h := one 0 turn (by omega) higher (by simp [visited])
        omega
      · omega
    have lower : turn ≤ count := by
      by_cases lower : count < turn
      · obtain ⟨j, hj, h⟩ := all count lower
        have jturn : j < turn := by omega
        dsimp [visited] at h
        rw [Nat.mod_eq_of_lt jturn] at h
        omega
      · omega
    omega
  · intro h
    subst count
    refine ⟨ht, ?_, ?_⟩
    · intro i j hi hj eq
      simpa [visited, Nat.mod_eq_of_lt hi, Nat.mod_eq_of_lt hj] using eq
    · intro k hk
      exact ⟨k, hk, Nat.mod_eq_of_lt hk⟩

theorem scopedCover {e : ImageData} {w : World} {i : Hub} (h : Admits e w) :
    answer w i ↔ (pitches e i).sum = e.detents ∧ registered e i := by
  rcases h with ⟨eq, _r, _l, _m, steps⟩
  have turn : 0 < w.observed.detents := by
    have h := (steps 0).2
    omega
  rw [eq] at turn
  unfold answer wraps
  rw [eq]
  exact and_congr (fullDisk _ _ turn) Iff.rfl

theorem radialRoom {e : ImageData} {w : World} (h : Admits e w) :
    PositiveDisk w := ⟨h.2.1, h.2.2.2.2⟩

end Canopy
