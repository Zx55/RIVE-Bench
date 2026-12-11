import Spec

namespace Courtyard

theorem clipBand {domain output : Band} {x m c : Int}
    (xInside : domain.Holds x)
    (h0 : output.Holds (m * domain.lo + c))
    (h1 : output.Holds (m * domain.hi + c)) : output.Holds (m * x + c) := by
  rcases xInside with ⟨xmin, xmax⟩
  rcases h0 with ⟨low0, high0⟩
  rcases h1 with ⟨low1, high1⟩
  by_cases sign : 0 ≤ m
  · have a := Int.mul_le_mul_of_nonneg_left xmin sign
    have b := Int.mul_le_mul_of_nonneg_left xmax sign
    exact ⟨by omega, by omega⟩
  · have a := Int.mul_le_mul_of_nonpos_left (by omega : m ≤ 0) xmin
    have b := Int.mul_le_mul_of_nonpos_left (by omega : m ≤ 0) xmax
    exact ⟨by omega, by omega⟩

theorem transferIn {shadow height slope output : Band} {s h d : Int}
    (facts : CornerTransfer shadow height slope output)
    (hs : shadow.Holds s) (hh : height.Holds h) (hd : slope.Holds d) :
    output.Holds (1000 * s - h * d) := by
  have fixSD (i k : Bool) : output.Holds (1000 * shadow.end i - h * slope.end k) := by
    have form (v : Int) : 1000 * shadow.end i - v * slope.end k =
        (-slope.end k) * v + 1000 * shadow.end i := by
      rw [Int.neg_mul, Int.mul_comm (slope.end k) v]
      omega
    rw [form]
    apply clipBand hh
    · rw [← form]; exact facts i false k
    · rw [← form]; exact facts i true k
  have fixS (i : Bool) : output.Holds (1000 * shadow.end i - h * d) := by
    have form (v : Int) : 1000 * shadow.end i - h * v = (-h) * v + 1000 * shadow.end i := by
      rw [Int.neg_mul]
      omega
    rw [form]
    apply clipBand hd
    · rw [← form]; exact fixSD i false
    · rw [← form]; exact fixSD i true
  have form (v : Int) : 1000 * v - h * d = 1000 * v + (-(h * d)) := by omega
  rw [form]
  apply clipBand hs
  · rw [← form]; exact fixS false
  · rw [← form]; exact fixS true

theorem targetIn {shadow height slope limit target : Band} {s h d t : Int}
    (facts : CornerTransfer shadow height slope limit)
    (hs : shadow.Holds s) (hh : height.Holds h) (hd : slope.Holds d)
    (res : (Band.mk (-1000) 1000).Holds (inverseResidual t s d h))
    (low : 1000 * target.lo ≤ limit.lo - 1000)
    (high : limit.hi + 1000 ≤ 1000 * target.hi) : target.Holds t := by
  have inside := transferIn facts hs hh hd
  simp only [Band.Holds, inverseResidual] at inside res ⊢
  omega

theorem clipPositive {domain : Band} {x c m scale : Int} {f : Int → Int}
    (inside : domain.Holds x) (form : ∀ y, f y = m * y + c)
    (h0 : 0 < scale * f domain.lo) (h1 : 0 < scale * f domain.hi) :
    0 < scale * f x := by
  rw [form, Int.mul_add, ← Int.mul_assoc] at h0 h1 ⊢
  rcases inside with ⟨a, b⟩
  by_cases sign : 0 ≤ scale * m
  · have bound := Int.mul_le_mul_of_nonneg_left a sign
    omega
  · have bound := Int.mul_le_mul_of_nonpos_left (by omega : scale * m ≤ 0) b
    omega

theorem affineTX (ty ax ay y e v : Int) : difference v ty ax ay y e =
    (ay - y) * v + ((ax - e) * (y - ty) - e * (ay - y)) := by
  unfold difference
  rw [Int.sub_mul, Int.mul_comm v (ay - y)]
  omega

theorem affineTY (tx ax ay y e v : Int) : difference tx v ax ay y e =
    (-(ax - e)) * v + ((tx - e) * (ay - y) + (ax - e) * y) := by
  unfold difference
  rw [Int.mul_sub (ax - e), Int.neg_mul]
  omega

theorem affineAX (tx ty ay y e v : Int) : difference tx ty v ay y e =
    (y - ty) * v + ((tx - e) * (ay - y) - e * (y - ty)) := by
  unfold difference
  rw [Int.sub_mul v e (y - ty), Int.mul_comm v (y - ty)]
  omega

theorem affineAY (tx ty ax y e v : Int) : difference tx ty ax v y e =
    (tx - e) * v + ((ax - e) * (y - ty) - (tx - e) * y) := by
  unfold difference
  rw [Int.mul_sub (tx - e)]
  omega

theorem affineY (tx ty ax ay e v : Int) : difference tx ty ax ay v e =
    ((ax - e) - (tx - e)) * v + ((tx - e) * ay - (ax - e) * ty) := by
  unfold difference
  rw [Int.mul_sub (tx - e), Int.mul_sub (ax - e), Int.sub_mul (ax - e) (tx - e) v]
  omega

theorem affineEdge (tx ty ax ay y v : Int) : difference tx ty ax ay y v =
    (- (ay - y) - (y - ty)) * v + (tx * (ay - y) + ax * (y - ty)) := by
  unfold difference
  rw [Int.sub_mul, Int.sub_mul, Int.sub_mul, Int.neg_mul,
      Int.mul_comm v (ay - y), Int.mul_comm v (y - ty)]
  omega

theorem signIn {tx ty ax ay y edge : Band} {x t a b q e orientation : Int}
    (hyp : CornerSign tx ty ax ay y edge orientation)
    (hx : tx.Holds x) (ht : ty.Holds t) (ha : ax.Holds a) (hb : ay.Holds b)
    (hq : y.Holds q) (he : edge.Holds e) : 0 < orientation * difference x t a b q e := by
  have h1 (j k l m n : Bool) := clipPositive hx
    (affineTX (ty.end j) (ax.end k) (ay.end l) (y.end m) (edge.end n))
    (hyp false j k l m n) (hyp true j k l m n)
  have h2 (k l m n : Bool) := clipPositive ht
    (affineTY x (ax.end k) (ay.end l) (y.end m) (edge.end n))
    (h1 false k l m n) (h1 true k l m n)
  have h3 (l m n : Bool) := clipPositive ha
    (affineAX x t (ay.end l) (y.end m) (edge.end n))
    (h2 false l m n) (h2 true l m n)
  have h4 (m n : Bool) := clipPositive hb
    (affineAY x t a (y.end m) (edge.end n)) (h3 false m n) (h3 true m n)
  have h5 (n : Bool) := clipPositive hq
    (affineY x t a b (edge.end n)) (h4 false n) (h4 true n)
  exact clipPositive he (affineEdge x t a b q) (h5 false) (h5 true)

theorem coverage (w : World) (a : Fin 4) (plate : Fin 2) (span : Along w)
    (south : CoveredAt w a w.south plate) (north : CoveredAt w a w.north plate) : option w a := by
  refine ⟨span.1, span.2.1, span.2.2, ?_⟩
  have either : plate = 0 ∨ plate = 1 := by omega
  rcases either with rfl | rfl
  · exact Or.inl ⟨south, north⟩
  · exact Or.inr ⟨south, north⟩

theorem exclusion (w : World) (a : Fin 4) (bad : ∀ p, ¬ CoveredAt w a w.south p) : ¬ option w a := by
  intro holds
  rcases holds.2.2.2 with left | right
  · exact bad 0 left.1
  · exact bad 1 right.1

end Courtyard

namespace Courtyard

theorem alongOfBands {w : World} {ty south north ay : Band}
    (ht : ty.Holds w.target.y) (hs : south.Holds w.south)
    (hn : north.Holds w.north) (ha : ay.Holds w.anchorY)
    (a : ty.hi < south.lo) (b : south.hi < north.lo) (c : north.hi < ay.lo) : Along w := by
  unfold Along
  simp only [Band.Holds] at ht hs hn ha
  exact ⟨by omega, by omega, by omega⟩

end Courtyard

namespace Courtyard

theorem excludeEach (w : World) (a : Fin 4)
    (first : ¬ (CoveredAt w a w.south 0 ∧ CoveredAt w a w.north 0))
    (second : ¬ (CoveredAt w a w.south 1 ∧ CoveredAt w a w.north 1)) : ¬ option w a := by
  intro holds
  rcases holds.2.2.2 with left | right
  · exact first left
  · exact second right

end Courtyard
