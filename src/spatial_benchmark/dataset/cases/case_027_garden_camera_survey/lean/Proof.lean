import Spec

namespace GardenSurvey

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

theorem everySection {w : World} {a : Fin 4} {g : Fin 2} {f : Int}
    (inside : (Band.mk w.near w.far).Holds f)
    (left : clearAt w a g w.near) (right : clearAt w a g w.far) :
    clearAt w a g f := by
  intro x y
  have hl := left x y
  have hr := right x y
  unfold within at hl hr ⊢
  constructor
  · have bound := clipPositive (scale := 1) inside
      (affineY _ _ _ _ _)
      (by simpa only [Int.one_mul] using hl.1)
      (by simpa only [Int.one_mul] using hr.1)
    simpa only [Int.one_mul] using bound
  · let c := w.mounts a
    let px := w.rimX.end x
    let py := w.rimY.end y
    let b := (w.openings g).hi
    have leftSign : 0 < (-1 : Int) * difference c.x c.y px py w.near b := by
      rw [Int.neg_mul, Int.one_mul]
      exact Int.neg_pos_of_neg hl.2
    have rightSign : 0 < (-1 : Int) * difference c.x c.y px py w.far b := by
      rw [Int.neg_mul, Int.one_mul]
      exact Int.neg_pos_of_neg hr.2
    have bound := clipPositive inside (affineY c.x c.y px py b) leftSign rightSign
    rw [Int.neg_mul, Int.one_mul] at bound
    change difference c.x c.y px py f b < 0
    omega


theorem fitsFootprintAt {w : World} {a : Fin 4} {g : Fin 2} {x y f : Int}
    (xInside : w.rimX.Holds x) (yInside : w.rimY.Holds y)
    (corners : clearAt w a g f) :
    0 < difference (w.mounts a).x (w.mounts a).y x y f (w.openings g).lo ∧
    difference (w.mounts a).x (w.mounts a).y x y f (w.openings g).hi < 0 := by
  let c := w.mounts a
  let gap := w.openings g
  have positive : ∀ i j : Bool,
      0 < (1 : Int) * difference c.x c.y (w.rimX.end i) (w.rimY.end j) f gap.lo :=
    fun i j => by simpa only [Int.one_mul] using (corners i j).1
  have negative : ∀ i j : Bool,
      0 < (-1 : Int) * difference c.x c.y (w.rimX.end i) (w.rimY.end j) f gap.hi :=
    fun i j => by
      rw [Int.neg_mul, Int.one_mul]
      exact Int.neg_pos_of_neg (corners i j).2
  have enclosed (edge scale : Int)
      (bound : ∀ i j : Bool, 0 < scale * difference c.x c.y
          (w.rimX.end i) (w.rimY.end j) f edge) :
      0 < scale * difference c.x c.y x y f edge := by
    have atY (j : Bool) :
        0 < scale * difference c.x c.y x (w.rimY.end j) f edge :=
      clipPositive (f := fun v => difference c.x c.y v (w.rimY.end j) f edge)
        xInside (affineAX c.x c.y (w.rimY.end j) f edge) (bound false j) (bound true j)
    exact clipPositive (f := fun v => difference c.x c.y x v f edge)
      yInside (affineAY c.x c.y x f edge) (atY false) (atY true)
  have low := enclosed gap.lo 1 positive
  have high := enclosed gap.hi (-1) negative
  rw [Int.one_mul] at low
  rw [Int.neg_mul, Int.one_mul] at high
  change 0 < difference c.x c.y x y f gap.lo ∧ difference c.x c.y x y f gap.hi < 0
  exact ⟨low, by omega⟩

theorem clearFootprint {w : World} {a : Fin 4} {g : Fin 2} {x y f : Int}
    (xInside : w.rimX.Holds x) (yInside : w.rimY.Holds y)
    (sectionInside : (Band.mk w.near w.far).Holds f)
    (near : clearAt w a g w.near) (far : clearAt w a g w.far) :
    0 < difference (w.mounts a).x (w.mounts a).y x y f (w.openings g).lo ∧
    difference (w.mounts a).x (w.mounts a).y x y f (w.openings g).hi < 0 :=
  fitsFootprintAt xInside yInside (everySection sectionInside near far)

theorem sourceSide {w : World} {e : Observed} {i : Fin 4} {g : Fin 2} {f : Int}
    (model : Admissible w e) (inBand : e.face.Holds f)
    (fits : SourceFits e i g) : clearAt w i g f := by
  rcases model with ⟨_, _, _, rim, mounts, openings⟩
  intro x y
  have h := fits x y
  have m := mounts i
  have o := openings g
  have positive := signIn h.1 m.1 m.2 (rim x).1 (rim y).2 inBand o.1
  have negative := signIn h.2 m.1 m.2 (rim x).1 (rim y).2 inBand o.2
  unfold within
  simp only [Int.one_mul] at positive
  simp [Int.neg_mul] at negative
  exact ⟨positive, negative⟩

theorem sourceAccept {w : World} {e : Observed} {i : Fin 4} {g : Fin 2}
    (model : Admissible w e) (fit : SourceFits e i g) : sees w i := by
  have pair := And.intro (sourceSide model model.2.1 fit) (sourceSide model model.2.2.1 fit)
  have options : g = 0 ∨ g = 1 := by omega
  rcases options with rfl | rfl
  · exact Or.inl pair
  · exact Or.inr pair

theorem excludesAtCenter {w : World} {e : Observed} {a : Fin 4} {g : Fin 2}
    {xi yi right : Bool} (model : Admissible w e)
    (fails : BlocksBy e a g xi yi right) : ¬ clearAt w a g 0 := by
  rcases model with ⟨_, _, _, rim, mounts, openings⟩
  have m := mounts a
  have o := openings g
  intro pass
  have h := pass xi yi
  unfold within at h
  cases right
  · simp only [BlocksBy, Bool.false_eq_true, ite_false] at fails
    have bad := signIn fails m.1 m.2 (rim xi).1 (rim yi).2 (show (Band.mk 0 0).Holds 0 by decide) o.1
    simp [Int.neg_mul] at bad
    omega
  · simp only [BlocksBy, if_true] at fails
    have bad := signIn fails m.1 m.2 (rim xi).1 (rim yi).2 (show (Band.mk 0 0).Holds 0 by decide) o.2
    simp only [Int.one_mul] at bad
    omega

theorem sourceReject {w : World} {e : Observed} {a : Fin 4}
    {x₀ y₀ right₀ x₁ y₁ right₁ : Bool} (model : Admissible w e)
    (fails₀ : BlocksBy e a 0 x₀ y₀ right₀)
    (fails₁ : BlocksBy e a 1 x₁ y₁ right₁) : ¬ sees w a := by
  intro visible
  have mid : (Band.mk w.near w.far).Holds 0 := ⟨model.1.1, model.1.2.1⟩
  rcases visible with ⟨firstNear, firstFar⟩ | ⟨secondNear, secondFar⟩
  · exact excludesAtCenter model fails₀ (everySection mid firstNear firstFar)
  · exact excludesAtCenter model fails₁ (everySection mid secondNear secondFar)

end GardenSurvey
