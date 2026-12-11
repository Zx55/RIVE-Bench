import Spec

namespace IndexedRail

theorem plusBand (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (add a b) (x + y) := by
  unfold In add at *
  dsimp at *
  omega

theorem differenceBand (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (difference a b) (x - y) := by
  unfold In difference at *
  dsimp at *
  omega

theorem squareIncreasing {a b : Int} (nonneg : 0 ≤ a) (ordered : a ≤ b) :
    square a ≤ square b := by
  unfold square
  have upper : 0 ≤ b := Int.le_trans nonneg ordered
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ordered nonneg)
    (Int.mul_le_mul_of_nonneg_left ordered upper)

theorem squareDecreasing {a b : Int} (nonpos : b ≤ 0) (ordered : a ≤ b) :
    square b ≤ square a := by
  have h : square (-b) ≤ square (-a) :=
    squareIncreasing (by omega) (by omega)
  simpa only [square, Int.neg_mul_neg] using h

theorem squareIn (a : Band) (x : Int) (hx : In a x) :
    In (sqBand a) (square x) := by
  rcases hx with ⟨lo, hi⟩
  unfold In sqBand
  constructor
  · dsimp
    split
    · rename_i nonneg
      exact squareIncreasing nonneg lo
    · split
      · rename_i nonpos
        exact squareDecreasing nonpos hi
      · by_cases hp : 0 ≤ x
        · exact Int.mul_nonneg hp hp
        · have hn : 0 ≤ -x := by omega
          simpa only [Int.neg_mul_neg] using Int.mul_nonneg hn hn
  · dsimp
    by_cases h : 0 ≤ x
    · exact Int.le_trans (squareIncreasing h hi) (Int.le_max_right _ _)
    · exact Int.le_trans (squareDecreasing (by omega) lo) (Int.le_max_left _ _)

theorem distanceIn (a b : Box) (p q : Point) (hp : Contains a p) (hq : Contains b q) :
    In (d2Band a b) (d2 p q) :=
  plusBand _ _ _ _
    (squareIn _ _ (differenceBand _ _ _ _ hp.1 hq.1))
    (squareIn _ _ (differenceBand _ _ _ _ hp.2 hq.2))

theorem certainHit {a b : Box} {r : Band} {p q : Point} {reach : Int}
    (hp : Contains a p) (hq : Contains b q) (hr : In r reach)
    (sep : (d2Band a b).hi ≤ (sqBand r).lo) :
    d2 p q ≤ square reach :=
  Int.le_trans (distanceIn a b p q hp hq).2
    (Int.le_trans sep (squareIn r reach hr).1)

theorem certainMiss {a b : Box} {r : Band} {p q : Point} {reach : Int}
    (hp : Contains a p) (hq : Contains b q) (hr : In r reach)
    (sep : (sqBand r).hi < (d2Band a b).lo) :
    ¬ d2 p q ≤ square reach := by
  have gap := Int.lt_of_le_of_lt (squareIn r reach hr).2 sep
  have outside := Int.lt_of_lt_of_le gap (distanceIn a b p q hp hq).1
  omega

theorem shellsSeparate {a b : Box} {p q : Point} {diameter : Int}
    (hp : Contains a p) (hq : Contains b q)
    (sep : square diameter < (d2Band a b).lo) :
    square diameter < d2 p q :=
  Int.lt_of_lt_of_le sep (distanceIn a b p q hp hq).1

end IndexedRail
