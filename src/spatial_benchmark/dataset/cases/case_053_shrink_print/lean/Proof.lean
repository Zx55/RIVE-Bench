import Spec

namespace ShrinkPrint

open SpatialProofs (Interval)

theorem addBand {a b : Interval} {d u v : Int} (hu : InBand a d u)
    (hv : InBand b d v) : InBand (addI a b) d (u + v) := by
  unfold InBand addI at *
  simp only [Int.add_mul]
  omega

private theorem affineFloor {c x l h z : Int} (hl : l ≤ x) (hh : x ≤ h)
    (atLow : z ≤ c * l) (atHigh : z ≤ c * h) : z ≤ c * x := by
  by_cases s : 0 ≤ c
  · exact Int.le_trans atLow (Int.mul_le_mul_of_nonneg_left hl s)
  · exact Int.le_trans atHigh (Int.mul_le_mul_of_nonpos_left (by omega) hh)

private theorem affineCeil {c x l h z : Int} (hl : l ≤ x) (hh : x ≤ h)
    (atLow : c * l ≤ z) (atHigh : c * h ≤ z) : c * x ≤ z := by
  by_cases s : 0 ≤ c
  · exact Int.le_trans (Int.mul_le_mul_of_nonneg_left hh s) atHigh
  · exact Int.le_trans (Int.mul_le_mul_of_nonpos_left (by omega) hl) atLow

private theorem scaleProductLo {l a b d e : Int}
    (h : l ≤ a * b) (hd : 0 ≤ d) (he : 0 ≤ e) : l * (d * e) ≤ (a * d) * (b * e) := by
  have scaled := Int.mul_le_mul_of_nonneg_right h (Int.mul_nonneg hd he)
  have move : (a * d) * (b * e) = (a * b) * (d * e) := by ac_rfl
  rw [move]
  exact scaled

private theorem scaleProductHi {h a b d e : Int}
    (h' : a * b ≤ h) (hd : 0 ≤ d) (he : 0 ≤ e) : (a * d) * (b * e) ≤ h * (d * e) := by
  have scaled := Int.mul_le_mul_of_nonneg_right h' (Int.mul_nonneg hd he)
  have move : (a * d) * (b * e) = (a * b) * (d * e) := by ac_rfl
  rw [move]
  exact scaled

theorem mulBand {a b : Interval} {d e u v : Int} (hd : 0 ≤ d) (he : 0 ≤ e)
    (hu : InBand a d u) (hv : InBand b e v) : InBand (mulI a b) (d * e) (u * v) := by
  let k := mulI a b
  have l₀ : k.lo ≤ a.lo * b.lo := Int.le_trans (Int.min_le_left _ _) (Int.min_le_left _ _)
  have l₁ : k.lo ≤ a.lo * b.hi := Int.le_trans (Int.min_le_left _ _) (Int.min_le_right _ _)
  have l₂ : k.lo ≤ a.hi * b.lo := Int.le_trans (Int.min_le_right _ _) (Int.min_le_left _ _)
  have l₃ : k.lo ≤ a.hi * b.hi := Int.le_trans (Int.min_le_right _ _) (Int.min_le_right _ _)
  have h₀ : a.lo * b.lo ≤ k.hi := Int.le_trans (Int.le_max_left _ _) (Int.le_max_left _ _)
  have h₁ : a.lo * b.hi ≤ k.hi := Int.le_trans (Int.le_max_right _ _) (Int.le_max_left _ _)
  have h₂ : a.hi * b.lo ≤ k.hi := Int.le_trans (Int.le_max_left _ _) (Int.le_max_right _ _)
  have h₃ : a.hi * b.hi ≤ k.hi := Int.le_trans (Int.le_max_right _ _) (Int.le_max_right _ _)
  have lowLeft := affineFloor hv.1 hv.2 (scaleProductLo l₀ hd he) (scaleProductLo l₁ hd he)
  have lowRight := affineFloor hv.1 hv.2 (scaleProductLo l₂ hd he) (scaleProductLo l₃ hd he)
  have highLeft := affineCeil hv.1 hv.2 (scaleProductHi h₀ hd he) (scaleProductHi h₁ hd he)
  have highRight := affineCeil hv.1 hv.2 (scaleProductHi h₂ hd he) (scaleProductHi h₃ hd he)
  rw [Int.mul_comm (a.lo * d) v] at lowLeft highLeft
  rw [Int.mul_comm (a.hi * d) v] at lowRight highRight
  have lower := affineFloor hu.1 hu.2 lowLeft lowRight
  have upper := affineCeil hu.1 hu.2 highLeft highRight
  rw [Int.mul_comm v u] at lower upper
  exact ⟨lower, upper⟩

theorem subBand {a b : Interval} {d u v : Int} (hu : InBand a d u)
    (hv : InBand b d v) : InBand (subI a b) d (u - v) := by
  unfold InBand subI at *
  simp only [Int.sub_mul]
  omega

theorem scaleBand {s : Interval} {d n m : Int} (hm : 0 ≤ m) (h : InBand s d n) :
    InBand (scaleI m s) d (m * n) := by
  unfold InBand scaleI
  simp only [Int.mul_assoc]
  exact ⟨Int.mul_le_mul_of_nonneg_left h.1 hm, Int.mul_le_mul_of_nonneg_left h.2 hm⟩

theorem raiseBand {s : Interval} {d q n : Int} (h : InBand s d n) (hq : 0 ≤ q) :
    InBand s (d*q) (n*q) := by
  unfold InBand
  rw [← Int.mul_assoc, ← Int.mul_assoc s.hi]
  exact ⟨Int.mul_le_mul_of_nonneg_right h.1 hq, Int.mul_le_mul_of_nonneg_right h.2 hq⟩

theorem shiftBand {f p c : Interval} {a x y d : Int} (hd : 0 ≤ d)
    (ha : InBand f d a) (hx : InBand p d x) (hy : InBand c d y) :
    InBand (shiftI f p c) (d*d) (shift d a x y) :=
  subBand (mulBand hd hd ha hx) (raiseBand (scaleBand (by decide) hy) hd)

theorem distanceBand {e : Evidence} {w : World} {i j : Fin 4} (obs : Admits e w) :
    InBand (distanceI e i j) ((w.den*w.den)*w.den) (distance w i j) := by
  have hd := Int.le_of_lt obs.1
  have dd := Int.mul_nonneg hd hd
  have a := obs.2.2 i
  have n := a.2.2.2 j
  have f := obs.2.1
  have x := mulBand dd hd (shiftBand hd f.1 a.1.1 a.2.2.1.1) n.1.1
  have y := mulBand dd hd (shiftBand hd f.2 a.1.2 a.2.2.1.2) n.1.2
  exact subBand (raiseBand (raiseBand (scaleBand (show 0 ≤ K*K by decide) n.2) hd) hd)
    (addBand x y)

theorem supportBand {e : Evidence} {w : World} {i j : Fin 4} (obs : Admits e w) :
    let t := (w.den*w.den)*w.den
    InBand (supportI e i j) (t*t) (supportSq w i j) := by
  have hd := Int.le_of_lt obs.1
  have dd := Int.mul_nonneg hd hd
  have t := Int.mul_nonneg dd hd
  have a := obs.2.2 i
  have n := a.2.2.2 j
  have f := obs.2.1
  have x := mulBand dd hd (mulBand hd hd a.2.1 f.1) n.1.1
  have y := mulBand dd hd (mulBand hd hd a.2.1 f.2) n.1.2
  exact addBand (mulBand t t x x) (mulBand t t y y)

theorem below {a b : Interval} {d x y : Int} (hd : 0 < d) (left : InBand a d x)
    (right : InBand b d y) (gap : a.hi < b.lo) : x < y :=
  Int.lt_of_le_of_lt left.2
    (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right gap hd) right.1)

theorem atMost {a b : Interval} {d x y : Int} (hd : 0 ≤ d)
    (left : InBand a d x) (right : InBand b d y) (gap : a.hi ≤ b.lo) : x ≤ y :=
  Int.le_trans left.2 (Int.le_trans (Int.mul_le_mul_of_nonneg_right gap hd) right.1)

theorem sideIn {e : Evidence} {w : World} {i j : Fin 4}
    (obs : Admits e w) (g : guardedIn e i j) : SideAllows w i j := by
  have z := distanceBand (i := i) (j := j) obs
  have d0 := Int.le_of_lt obs.1
  have d := Int.mul_nonneg (Int.mul_nonneg d0 d0) d0
  exact ⟨Int.le_trans (Int.mul_nonneg g.1 d) z.1,
         atMost (Int.mul_nonneg d d) (supportBand obs) (mulBand d d z z) g.2⟩

theorem sideOut {e : Evidence} {w : World} {i j : Fin 4}
    (obs : Admits e w) (g : guardedOut e i j) : ¬ SideAllows w i j := by
  intro pass
  have z := distanceBand (i := i) (j := j) obs
  have d := Int.mul_pos (Int.mul_pos obs.1 obs.1) obs.1
  rcases g with negative | tooSmall
  · exact (Int.not_lt.mpr pass.1) (by simpa only [Int.zero_mul] using
      (Int.lt_of_le_of_lt z.2 (Int.mul_lt_mul_of_pos_right negative d)))
  · have d0 := Int.le_of_lt d
    exact (Int.not_lt.mpr pass.2)
      (below (Int.mul_pos d d) (mulBand d0 d0 z z) (supportBand obs) tooSmall)

theorem certifyIn {e : Evidence} {w : World} {i : Fin 4}
    (obs : Admits e w) (guards : ∀ j, guardedIn e i j) : Fits w i :=
  fun j => sideIn obs (guards j)

theorem certifyOut {e : Evidence} {w : World} {i j : Fin 4}
    (obs : Admits e w) (guard : guardedOut e i j) : ¬ Fits w i :=
  fun all => sideOut obs guard (all j)

/-- The planar support bound behind the four signed affine half-spaces. -/
theorem cauchyPair (a b x y : Int) :
    square (a*x+b*y) ≤ (square a + square b)*(square x + square y) := by
  have cross : 0 ≤ (a*y-b*x)*(a*y-b*x) := by
    by_cases h : 0 ≤ a*y-b*x
    · exact Int.mul_nonneg h h
    · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)
  have p : (a*x)*(a*x) = (a*a)*(x*x) := by ac_rfl
  have q : (a*y)*(a*y) = (a*a)*(y*y) := by ac_rfl
  have r : (b*x)*(b*x) = (b*b)*(x*x) := by ac_rfl
  have t : (b*y)*(b*y) = (b*b)*(y*y) := by ac_rfl
  have l : (b*y)*(a*x) = (a*x)*(b*y) := by ac_rfl
  have m : (b*x)*(a*y) = (a*x)*(b*y) := by ac_rfl
  have n : (a*y)*(b*x) = (a*x)*(b*y) := by ac_rfl
  simp only [square, Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul] at cross ⊢
  simp only [p, q, r, t, l, m, n] at cross ⊢
  omega

end ShrinkPrint
