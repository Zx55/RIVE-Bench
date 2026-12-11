import Spec

namespace PottingStand

theorem sqMono {a b : Int} (ha : 0 ≤ a) (h : a ≤ b) : sq a ≤ sq b := by
  have h1 := Int.mul_le_mul_of_nonneg_left h ha
  have h2 := Int.mul_le_mul_of_nonneg_right h (Int.le_trans ha h)
  exact Int.le_trans h1 h2

theorem sqNeg (a : Int) : sq (-a) = sq a := by
  simp [sq, Int.neg_mul, Int.mul_neg]

theorem sqUpper {x r : Int} (h1 : -r ≤ x) (h2 : x ≤ r) : sq x ≤ sq r := by
  by_cases h : 0 ≤ x
  · exact sqMono h h2
  · rw [← sqNeg x]
    exact sqMono (by omega) (by omega)

theorem sqLower {x r : Int} (h : 0 ≤ r) (cases : r ≤ x ∨ x ≤ -r) : sq r ≤ sq x := by
  rcases cases with h1 | h2
  · exact sqMono h h1
  · rw [← sqNeg x]
    exact sqMono h (by omega)

theorem twoAxisBounds {a b : Band} {x y : Int} (hx : holds a x) (hy : holds b y) :
    sq (axisLower a b) ≤ sq (x - y) ∧ sq (x - y) ≤ sq (axisUpper a b) := by
  have hpos : 0 ≤ axisLower a b := by
    unfold axisLower
    omega
  have hleft : axisLower a b ≤ x - y ∨ x - y ≤ -(axisLower a b) := by
    unfold axisLower
    rcases hx with ⟨_, _⟩
    rcases hy with ⟨_, _⟩
    omega
  have hr : x - y ≤ axisUpper a b := by
    unfold axisUpper
    rcases hx with ⟨_, _⟩
    rcases hy with ⟨_, _⟩
    omega
  have hl : -(axisUpper a b) ≤ x - y := by
    unfold axisUpper
    rcases hx with ⟨_, _⟩
    rcases hy with ⟨_, _⟩
    omega
  exact ⟨sqLower hpos hleft, sqUpper hl hr⟩

theorem distanceBounds {a b : Box} {p q : Point} (ha : observed a p) (hb : observed b q) :
    distanceLower a b ≤ distanceSq p q ∧ distanceSq p q ≤ distanceUpper a b := by
  have h1 := twoAxisBounds ha.1 hb.1
  have h2 := twoAxisBounds ha.2 hb.2
  exact ⟨Int.add_le_add h1.1 h2.1, Int.add_le_add h1.2 h2.2⟩

theorem sourceDecision {target : Box} {pots : Fin 4 → Box} {center : Point}
    {positions : Fin 4 → Point} {i : Fin 4} (h : observed target center)
    (hp : ∀ j, observed (pots j) (positions j))
    (cert : ∀ j : Fin 4, i ≠ j → distanceUpper target (pots i) < distanceLower target (pots j)) :
    closest (fun j => distanceSq center (positions j)) i := by
  intro j hne
  exact Int.lt_of_le_of_lt (distanceBounds h (hp i)).2
    (Int.lt_of_lt_of_le (cert j hne) (distanceBounds h (hp j)).1)

theorem rejectOther {d : Fin 4 → Int} {i j : Fin 4} (h : closest d i) (hne : i ≠ j) :
    ¬ closest d j := by
  intro bad
  exact Int.lt_irrefl _ (Int.lt_trans (h j hne) (bad i (Ne.symm hne)))

theorem maxMul (s a b : Int) (hs : 0 ≤ s) :
    max (s * a) (s * b) = s * max a b := by
  rcases Int.le_total a b with hab | hba
  · rw [Int.max_eq_right (Int.mul_le_mul_of_nonneg_left hab hs), Int.max_eq_right hab]
  · rw [Int.max_eq_left (Int.mul_le_mul_of_nonneg_left hba hs), Int.max_eq_left hba]

theorem lowerScale (s : Int) (a b : Box) (hs : 0 ≤ s) :
    distanceLower (atScale s a) (atScale s b) = (s*s) * distanceLower a b := by
  have h1 (u v : Band) :
      axisLower ⟨s*u.lo, s*u.hi⟩ ⟨s*v.lo, s*v.hi⟩ = s*axisLower u v := by
    unfold axisLower
    simp only [← Int.mul_sub, maxMul _ _ _ hs]
    simpa only [Int.mul_zero] using maxMul s 0 (max (v.lo - u.hi) (u.lo - v.hi)) hs
  unfold distanceLower atScale
  rw [h1 a.x b.x, h1 a.y b.y]
  simp only [sq, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]

theorem upperScale (s : Int) (a b : Box) (hs : 0 ≤ s) :
    distanceUpper (atScale s a) (atScale s b) = (s*s) * distanceUpper a b := by
  have h1 (u v : Band) :
      axisUpper ⟨s*u.lo, s*u.hi⟩ ⟨s*v.lo, s*v.hi⟩ = s*axisUpper u v := by
    unfold axisUpper
    simp only [← Int.mul_sub, maxMul _ _ _ hs]
  unfold distanceUpper atScale
  rw [h1 a.x b.x, h1 a.y b.y]
  simp only [sq, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]

theorem sourceAtScale {s : Int} {target : Box} {pots : Fin 4 → Box} {center : Point}
    {positions : Fin 4 → Point} {i : Fin 4} (hs : 0 < s)
    (h : observed (atScale s target) center)
    (hp : ∀ j, observed (atScale s (pots j)) (positions j))
    (cert : ∀ j : Fin 4, i ≠ j → distanceUpper target (pots i) < distanceLower target (pots j)) :
    closest (fun j => distanceSq center (positions j)) i := by
  apply sourceDecision h hp
  intro j hj
  rw [upperScale _ _ _ (Int.le_of_lt hs), lowerScale _ _ _ (Int.le_of_lt hs)]
  exact Int.mul_lt_mul_of_pos_left (cert j hj) (Int.mul_pos hs hs)

end PottingStand
