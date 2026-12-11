import Spec

namespace ReedPatio

theorem squareDifference (x p q : Int) :
    (q - x) * (q - x) - (p - x) * (p - x) = (q - p) * (q + p - 2*x) := by
  have twice : 2*x = x+x := by omega
  simp only [twice, Int.sub_mul, Int.mul_sub, Int.mul_add]
  rw [Int.mul_comm x q, Int.mul_comm x p, Int.mul_comm q p]
  omega

-- The arbitrary positive denominator covers all rational positions in the interval.
theorem continuousNearestPair (obs : Observation) (world : World) (scale : Int)
    (positive : 0 < scale) (seen : FitsAt obs scale world)
    (pick other : Fin 4) (sufficient : SufficientPair obs pick other) :
    distanceNumerator world pick < distanceNumerator world other := by
  obtain ⟨⟨h1lo, h1hi⟩, ⟨h2lo, h2hi⟩, pavers⟩ := seen
  have lo : scale * lower obs ≤ world.pot := by
    unfold lower
    by_cases h : obs.view1.lo ≤ obs.view2.lo
    · simpa [Int.max_eq_right h] using h2lo
    · have hh : obs.view2.lo ≤ obs.view1.lo := by omega
      simpa [Int.max_eq_left hh] using h1lo
  have hi : world.pot ≤ scale * upper obs := by
    unfold upper
    by_cases h : obs.view1.hi ≤ obs.view2.hi
    · simpa [Int.min_eq_left h] using h1hi
    · have hh : obs.view2.hi ≤ obs.view1.hi := by omega
      simpa [Int.min_eq_right hh] using h2hi
  obtain ⟨plo, phi⟩ := pavers pick
  obtain ⟨qlo, qhi⟩ := pavers other
  have factor := squareDifference world.pot (world.paver pick) (world.paver other)
  unfold distanceNumerator
  rcases sufficient with ⟨order, midpoint⟩ | ⟨order, midpoint⟩
  · have ordered := Int.mul_lt_mul_of_pos_left order positive
    have separated := Int.mul_lt_mul_of_pos_left midpoint positive
    rw [Int.mul_add, Int.mul_left_comm scale 2] at separated
    have delta : 0 < world.paver other - world.paver pick := by omega
    have side : 0 < world.paver other + world.paver pick - 2 * world.pot := by omega
    have product := Int.mul_pos delta side
    omega
  · have ordered := Int.mul_lt_mul_of_pos_left order positive
    have separated := Int.mul_lt_mul_of_pos_left midpoint positive
    rw [Int.mul_add, Int.mul_left_comm scale 2] at separated
    have delta : world.paver other - world.paver pick < 0 := by omega
    have side : world.paver other + world.paver pick - 2 * world.pot < 0 := by omega
    have product := Int.mul_pos_of_neg_of_neg delta side
    omega

theorem excludes (world : World) (pick other : Fin 4) (different : pick ≠ other)
    (nearer : distanceNumerator world pick < distanceNumerator world other) : ¬ nearest world other := by
  intro claimed
  have contradiction := claimed pick (Ne.symm different)
  omega

end ReedPatio
