import Spec

namespace WateringWand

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

theorem squareMonotone {a b : Int} (nonneg : 0 ≤ a) (ordered : a ≤ b) :
    sq a ≤ sq b := by
  unfold sq
  have upper : 0 ≤ b := Int.le_trans nonneg ordered
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ordered nonneg)
    (Int.mul_le_mul_of_nonneg_left ordered upper)

theorem reverseSquares {a b : Int} (nonpos : b ≤ 0) (ordered : a ≤ b) :
    sq b ≤ sq a := by
  have h : sq (-b) ≤ sq (-a) :=
    squareMonotone (by omega) (by omega)
  simpa only [sq, Int.neg_mul_neg] using h

theorem squaredBound (a : Band) (x : Int) (hx : In a x) :
    In (sqBand a) (sq x) := by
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

theorem distanceBound (eyes target : Region) (a b : Point)
    (ha : inside eyes a) (hb : inside target b) :
    In (distanceBand eyes target) (distSq a b) := by
  exact plusBound _ _ _ _
    (plusBound _ _ _ _
      (squaredBound _ _ (minusBound _ _ _ _ ha.1 hb.1))
      (squaredBound _ _ (minusBound _ _ _ _ ha.2.1 hb.2.1)))
    (squaredBound _ _ (minusBound _ _ _ _ ha.2.2 hb.2.2))

theorem supported (e : Evidence) (target : Region) (w : World)
    (h : admits e w) (t : inside target w.bead) (q : Pick)
    (gap : (distanceBand (e.eye q) target).hi ≤ (sqBand e.length).lo) :
    reach w q := by
  have hi := (distanceBound _ _ _ _ (h.2.2 q) t).2
  have lo := (squaredBound _ _ h.2.1).1
  exact Int.le_trans (Int.le_trans hi gap) lo

theorem rejected (e : Evidence) (target : Region) (w : World)
    (h : admits e w) (t : inside target w.bead) (q : Pick)
    (gap : (sqBand e.length).hi < (distanceBand (e.eye q) target).lo) :
    ¬ reach w q := by
  intro r
  have lo := (distanceBound _ _ _ _ (h.2.2 q) t).1
  have hi := (squaredBound _ _ h.2.1).2
  unfold reach at r
  omega

end WateringWand
