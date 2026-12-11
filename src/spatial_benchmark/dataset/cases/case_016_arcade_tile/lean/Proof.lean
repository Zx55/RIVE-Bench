import Spec

namespace TileArcade
open SpatialProofs (Interval)

theorem sourceHasSeat {e : Evidence} {w : World} (h : Admissible e w) :
    w.installed ∈ sourceTurns e := by
  have inTurns : w.installed ∈ turns := by cases hq : w.installed <;> decide
  unfold sourceTurns
  simp [inTurns, h.ears, h.bores]

theorem sourceUniqueSeat {e : Evidence} {w : World} {q : Turn}
    (h : Admissible e w) (unique : sourceTurns e = [q]) : w.installed = q := by
  have inTurns := sourceHasSeat h
  rw [unique] at inTurns
  simpa using inTurns

theorem sourceVerifiesHit {e : Evidence} {w : World} {p : Pick}
    (h : Admissible e w) (margin : SourceHit (e.marker p)) : Passes w p := by
  have interval := h.bounds p
  rcases interval with ⟨hx, hy, hr⟩
  unfold Interval.Contains at hx hy hr
  rcases margin with ⟨front, left, right⟩
  exact ⟨by omega, by omega, Or.inl (by omega)⟩

theorem squareBound {x r : Int} (nr : 0 ≤ r) (hx : r ≤ x) : r*r ≤ x*x := by
  have nx : 0 ≤ x := by omega
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right hx nr) (Int.mul_le_mul_of_nonneg_left hx nx)

theorem squareNonneg (x : Int) : 0 ≤ x*x := by
  by_cases hx : 0 ≤ x
  · exact Int.mul_nonneg hx hx
  · have nx : 0 ≤ -x := by omega
    simpa only [Int.neg_mul_neg] using Int.mul_nonneg nx nx

theorem behind (u v r : Int) (nr : 0 ≤ r) (hu : u ≤ -r) : ¬ Through u v r := by
  rintro ⟨left, right, forward | close⟩
  · omega
  · have hu' : r ≤ -u := by omega
    have d : r*r ≤ u*u := by simpa only [Int.neg_mul_neg] using squareBound nr hu'
    have vNonneg := squareNonneg v
    omega

theorem sourceVerifiesMiss {e : Evidence} {w : World} {p : Pick}
    (h : Admissible e w) (margin : SourceMiss (e.marker p)) : ¬ Passes w p := by
  rcases h.bounds p with ⟨hx, hy, hr⟩
  unfold Interval.Contains at hx hy hr
  rcases margin with ⟨nonnegative, back | left | right⟩
  · exact behind _ _ _ (by omega) (by omega)
  · intro hit
    have lateral := hit.2.1
    omega
  · intro hit
    have lateral := hit.1
    omega

end TileArcade
