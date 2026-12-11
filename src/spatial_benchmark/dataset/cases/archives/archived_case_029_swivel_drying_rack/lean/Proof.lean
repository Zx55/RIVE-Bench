import Spec

namespace SwivelRack

theorem squareStrict {a b : Nat} (h : a < b) : square a < square b :=
  Nat.mul_lt_mul_of_lt_of_le h (Nat.le_of_lt h) (by omega)

theorem closerInRow {w : World} {i j : Fin 4}
    (less : gap (parkedX w) (w.row.hook i) < gap (parkedX w) (w.row.hook j)) :
    score w i < score w j :=
  Nat.add_lt_add_right (Nat.add_lt_add_right (squareStrict less) _) _

theorem disjointClosest {w : World} {i j : Fin 4}
    (closest : Closest w i) (different : j ≠ i) : ¬ Closest w j := by
  intro impossible
  have h := closest j different
  have k := impossible i (Ne.symm different)
  omega

theorem upperOwner {w : World} (obs : Seen fromLeft w) : w.upper = true := by
  rw [Seen] at obs
  rcases obs with ⟨before, after, _, amount, _, _, _, _, _, _⟩
  simp [Band.In, fromLeft] at before amount
  cases u : w.upper with
  | true => rfl
  | false =>
    simp [turnedX25, fromLeft, u] at after
    omega

theorem lowerOwner {w : World} (obs : Seen fromRight w) : w.upper = false := by
  rw [Seen] at obs
  rcases obs with ⟨before, _, after, amount, _, _, _, _, _, _⟩
  simp [Band.In, fromRight] at before amount
  cases u : w.upper with
  | false => rfl
  | true =>
    simp [turnedX25, fromRight, u] at after
    omega

theorem gapIncreasing {x y : Int} (h : y ≤ x) : (gap x y : Int) = x-y :=
  Int.natAbs_of_nonneg (by omega)

theorem gapDecreasing {x y : Int} (h : x ≤ y) : (gap x y : Int) = y-x := by
  unfold gap
  rw [← Int.natAbs_neg (x-y), Int.natAbs_of_nonneg (by omega)]
  omega

theorem fourCases (j : Fin 4) : j = 0 ∨ j = 1 ∨ j = 2 ∨ j = 3 := by
  have h := j.isLt
  have split : j.val = 0 ∨ j.val = 1 ∨ j.val = 2 ∨ j.val = 3 := by omega
  rcases split with a|b|c|d
  · exact Or.inl (Fin.ext a)
  · exact Or.inr (Or.inl (Fin.ext b))
  · exact Or.inr (Or.inr (Or.inl (Fin.ext c)))
  · exact Or.inr (Or.inr (Or.inr (Fin.ext d)))

theorem rightWins (w : World)
    (x : (⟨675,765⟩ : Band).In (parkedX w))
    (a : (⟨1051,1091⟩ : Band).In w.row.a)
    (b : (⟨-645,-605⟩ : Band).In w.row.b)
    (c : (⟨-1072,-1032⟩ : Band).In w.row.c)
    (d : (⟨621,661⟩ : Band).In w.row.d) : Closest w 3 := by
  simp [Band.In] at x a b c d
  intro j different
  apply closerInRow
  apply Int.ofNat_lt.mp
  rcases fourCases j with rfl|rfl|rfl|rfl
  · change (gap (parkedX w) w.row.d : Int) < (gap (parkedX w) w.row.a : Int)
    rw [gapIncreasing (by omega), gapDecreasing (by omega)]
    omega
  · change (gap (parkedX w) w.row.d : Int) < (gap (parkedX w) w.row.b : Int)
    rw [gapIncreasing (by omega), gapIncreasing (by omega)]
    omega
  · change (gap (parkedX w) w.row.d : Int) < (gap (parkedX w) w.row.c : Int)
    rw [gapIncreasing (by omega), gapIncreasing (by omega)]
    omega
  · exact False.elim (different rfl)

theorem leftWins (w : World)
    (x : (⟨-765,-675⟩ : Band).In (parkedX w))
    (a : (⟨1051,1091⟩ : Band).In w.row.a)
    (b : (⟨-645,-605⟩ : Band).In w.row.b)
    (c : (⟨-1072,-1032⟩ : Band).In w.row.c)
    (d : (⟨621,661⟩ : Band).In w.row.d) : Closest w 1 := by
  simp [Band.In] at x a b c d
  intro j different
  apply closerInRow
  apply Int.ofNat_lt.mp
  rcases fourCases j with rfl|rfl|rfl|rfl
  · change (gap (parkedX w) w.row.b : Int) < (gap (parkedX w) w.row.a : Int)
    rw [gapDecreasing (by omega), gapDecreasing (by omega)]
    omega
  · exact False.elim (different rfl)
  · change (gap (parkedX w) w.row.b : Int) < (gap (parkedX w) w.row.c : Int)
    rw [gapDecreasing (by omega), gapIncreasing (by omega)]
    omega
  · change (gap (parkedX w) w.row.b : Int) < (gap (parkedX w) w.row.d : Int)
    rw [gapDecreasing (by omega), gapDecreasing (by omega)]
    omega

theorem sourceRight (w : World) (evidence : Seen fromLeft w) : Closest w 3 := by
  have u := upperOwner evidence
  rcases evidence with ⟨_, _, _, amt, right, _, a, b, c, d⟩
  have park : parkedX w = w.radiusAlong := by simp [parkedX, rightPark, u, right, fromLeft]
  exact rightWins w (by simpa [park, fromLeft] using amt) a b c d

theorem sourceLeft (w : World) (evidence : Seen fromRight w) : Closest w 1 := by
  have u := lowerOwner evidence
  rcases evidence with ⟨_, _, _, amt, _, left, a, b, c, d⟩
  simp [Band.In, fromRight] at amt
  have park : parkedX w = -w.radiusAlong := by simp [parkedX, rightPark, u, left, fromRight]
  exact leftWins w (by simp [Band.In, park]; omega) a b c d

end SwivelRack
