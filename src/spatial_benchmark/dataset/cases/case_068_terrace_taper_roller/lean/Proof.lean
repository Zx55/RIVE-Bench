import Spec

namespace TerraceRoll

theorem positiveSource {e : Observation} {w : World} (k : Site) (h : Admits e w)
    (tested : Positive e k) : answer w k := by
  rcases h with ⟨p, laws, bounds⟩
  have proof := bounds k
  have arc := laws k
  unfold LocalAdmits Bound at proof
  dsimp at proof arc
  rcases proof with ⟨⟨rl, rh⟩, ⟨pl, _⟩, before, after, _, _⟩
  unfold Positive at tested
  rcases tested with ⟨a, b, c, d⟩
  have a' := Int.mul_lt_mul_of_pos_left a p
  have b' := Int.mul_lt_mul_of_pos_left b p
  have c' := Int.mul_pos p c
  have d' := Int.mul_pos p d
  simp only [Int.mul_neg] at b'
  have mid := arc.2.2.2.1 (by omega) (by omega)
  unfold answer
  rw [mid]
  omega

theorem negativeSource {e : Observation} {w : World} (k : Site) (h : Admits e w)
    (tested : Rejected e k) : ¬ answer w k := by
  rcases h with ⟨p, laws, bounds⟩
  have proof := bounds k
  have arc := laws k
  unfold LocalAdmits Bound at proof
  dsimp at proof arc
  rcases proof with ⟨⟨rl, rh⟩, ⟨_, ph⟩, _, _, late, away⟩
  unfold answer Rejected at *
  rcases tested with a | b | c | d
  · have h' := Int.mul_le_mul_of_nonneg_left a (Int.le_of_lt p)
    have bound := arc.1
    omega
  · have h' := Int.mul_le_mul_of_nonneg_left b (Int.le_of_lt p)
    simp only [Int.mul_neg] at h'
    have bound := arc.2.1
    omega
  · have h' := Int.mul_pos p c
    have bound := arc.2.2.2.2 (by omega)
    omega
  · have h' := Int.mul_le_mul_of_nonneg_left d (Int.le_of_lt p)
    have bound := arc.2.2.1
    omega

end TerraceRoll
