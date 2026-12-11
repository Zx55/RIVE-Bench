import Spec

namespace ListeningDesk

theorem targetLane (e : Seen) (w : World) (h : admits e w) :
    terminal w.inlet w.crossed = terminal e.inlet e.crossed := by
  rw [h.1, h.2.1]

theorem plusBound (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (sum a b) (x + y) := by
  unfold In sum at *
  dsimp at *
  omega

theorem minusBound (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (minus a b) (x - y) := by
  unfold In minus at *
  dsimp at *
  omega

theorem squareMonotone {a b : Int} (nonneg : 0 ≤ a) (ordered : a ≤ b) :
    square a ≤ square b := by
  unfold square
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ordered nonneg)
    (Int.mul_le_mul_of_nonneg_left ordered (Int.le_trans nonneg ordered))

theorem reverseSquares {a b : Int} (nonpos : b ≤ 0) (ordered : a ≤ b) :
    square b ≤ square a := by
  have h : square (-b) ≤ square (-a) := squareMonotone (by omega) (by omega)
  simpa only [square, Int.neg_mul_neg] using h

theorem squaredBound (a : Band) (x : Int) (hx : In a x) :
    In (squareBand a) (square x) := by
  rcases hx with ⟨lo, hi⟩
  unfold In squareBand
  constructor
  · dsimp
    split
    · rename_i nonneg
      exact squareMonotone nonneg lo
    · split
      · rename_i nonpos
        exact reverseSquares nonpos hi
      · by_cases hp : 0 ≤ x
        · exact Int.mul_nonneg hp hp
        · have hn : 0 ≤ -x := by omega
          simpa only [square, Int.neg_mul_neg] using Int.mul_nonneg hn hn
  · dsimp
    by_cases h : 0 ≤ x
    · exact Int.le_trans (squareMonotone h hi) (Int.le_max_right _ _)
    · exact Int.le_trans (reverseSquares (by omega) lo) (Int.le_max_left _ _)

theorem distanceBound (e : Seen) (w : World) (h : admits e w) (p : Pick) :
    In (distanceBand e p) (distance w p) := by
  have targetMembership : Contains (e.plug (terminal e.inlet e.crossed)) (selected w) := by
    unfold selected
    rw [targetLane e w h]
    exact h.2.2.1 _
  exact plusBound _ _ _ _
    (squaredBound _ _ (minusBound _ _ _ _ (h.2.2.2 p).1 targetMembership.1))
    (squaredBound _ _ (minusBound _ _ _ _ (h.2.2.2 p).2 targetMembership.2))

theorem closer (e : Seen) (w : World) (h : admits e w) (p q : Pick)
    (hg : (distanceBand e p).hi < (distanceBand e q).lo) :
    distance w p < distance w q :=
  Int.lt_of_le_of_lt (distanceBound e w h p).2
    (Int.lt_of_lt_of_le hg (distanceBound e w h q).1)

theorem rejected (w : World) (p q : Pick) (different : p ≠ q)
    (nearer : distance w p < distance w q) : ¬ nearest w q := by
  intro verdict
  have reversed := verdict p (Ne.symm different)
  omega

end ListeningDesk
