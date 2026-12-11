import Spec

namespace GalleryCasing

theorem plusBound (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (add a b) (x + y) := by
  unfold In add at *
  dsimp at *
  omega

theorem minusBound (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (sub a b) (x - y) := by
  unfold In sub at *
  dsimp at *
  omega

theorem twiceBound (a : Band) (x : Int) (h : In a x) : In (twice a) (2*x) := by
  unfold In twice at *
  dsimp at *
  omega

theorem squareMonotone {a b : Int} (nonneg : 0 ≤ a) (ordered : a ≤ b) :
    Box.square a ≤ Box.square b := by
  unfold Box.square
  have upper : 0 ≤ b := Int.le_trans nonneg ordered
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ordered nonneg)
    (Int.mul_le_mul_of_nonneg_left ordered upper)

theorem reverseSquares {a b : Int} (nonpos : b ≤ 0) (ordered : a ≤ b) :
    Box.square b ≤ Box.square a := by
  have h : Box.square (-b) ≤ Box.square (-a) :=
    squareMonotone (by omega) (by omega)
  simpa only [Box.square, Int.neg_mul_neg] using h

theorem squaredBound (a : Band) (x : Int) (hx : In a x) :
    In (sqBand a) (Box.square x) := by
  rcases hx with ⟨lo, hi⟩
  unfold In sqBand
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
          simpa only [Int.neg_mul_neg] using Int.mul_nonneg hn hn
  · dsimp
    by_cases h : 0 ≤ x
    · exact Int.le_trans (squareMonotone h hi) (Int.le_max_right _ _)
    · exact Int.le_trans (reverseSquares (by omega) lo) (Int.le_max_left _ _)

theorem centerBound (e : Seen) (w : World) (h : admits e w) :
    In (centerBand e) (centerX2 w) :=
  plusBound e.green (sub e.total e.blue) w.green (coreRight w) h.2.1
    (minusBound e.total e.blue w.total w.blue h.1 h.2.2.1)

theorem distanceBound (e : Seen) (w : World) (h : admits e w) (p : Pick) :
    In (distanceBand e p) (distance4 w p) := by
  have hx := twiceBound (e.socket p).x (w.socket p).x (h.2.2.2.2 p).1
  have hy := minusBound (e.socket p).y e.transverse (w.socket p).y w.transverse
    (h.2.2.2.2 p).2 h.2.2.2.1
  have sx := minusBound (twice (e.socket p).x) (centerBand e) _ _ hx (centerBound e w h)
  exact plusBound _ _ _ _
    (squaredBound (axialBand e p) _ sx)
    (squaredBound (acrossBand e p) _ (twiceBound _ _ hy))

theorem closer (e : Seen) (w : World) (h : admits e w) (p q : Pick)
    (hg : (distanceBand e p).hi < (distanceBand e q).lo) :
    distance4 w p < distance4 w q :=
  Int.lt_of_le_of_lt (distanceBound e w h p).2
    (Int.lt_of_lt_of_le hg (distanceBound e w h q).1)

theorem rejected (w : World) (p q : Pick) (h : p ≠ q)
    (closerWitness : distance4 w p < distance4 w q) : ¬ nearest w q :=
  by
  intro hnear
  have other := hnear p (Ne.symm h)
  omega

end GalleryCasing
