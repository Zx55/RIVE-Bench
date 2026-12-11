import Spec

namespace Overspray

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

theorem leBand {a b : Interval} {d x y : Int} (hd : 0 ≤ d)
    (left : InBand a d x) (right : InBand b d y) (h : a.hi ≤ b.lo) : x ≤ y :=
  Int.le_trans left.2 (Int.le_trans (Int.mul_le_mul_of_nonneg_right h hd) right.1)

theorem ltBand {a b : Interval} {d x y : Int} (hd : 0 < d)
    (left : InBand a d x) (right : InBand b d y) (h : a.hi < b.lo) : x < y :=
  Int.lt_of_le_of_lt left.2 (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right h hd) right.1)

theorem constBand (d x : Int) : InBand ⟨x,x⟩ d (x*d) :=
  ⟨Int.le_refl _,Int.le_refl _⟩

private theorem squareNonneg (a : Int) : 0 ≤ sq a := by
  unfold sq
  by_cases h : 0 ≤ a
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)

private theorem squareLt {a b : Int} (h : a < b) (s : 0 ≤ a) : sq a < sq b := by
  have hp : 0 < b := by omega
  unfold sq
  exact Int.lt_of_le_of_lt
    (Int.mul_le_mul_of_nonneg_left (Int.le_of_lt h) s)
    (Int.mul_lt_mul_of_pos_right h hp)

private theorem diskAxis {x other radius : Int} (h : 0 ≤ radius)
    (distance : sq x + sq other ≤ sq radius) : -radius ≤ x ∧ x ≤ radius := by
  have hn := squareNonneg other
  constructor
  · by_cases hno : -radius ≤ x
    · exact hno
    · have bad := squareLt (a := radius) (b := -x) (by omega) h
      unfold sq at bad
      rw [Int.neg_mul_neg] at bad
      unfold sq at distance hn
      omega
  · by_cases hno : x ≤ radius
    · exact hno
    · have bad := squareLt (a := radius) (b := x) (by omega) h
      omega

theorem diskSquare {w : World} {i : Fin 4} {p : Point}
    (ph : Physical w) (hp : 0 < p.den) (h : diskAt w i p) :
    ((w.scene.print i).x-(w.scene.print i).radius)*p.den ≤ p.x*w.den ∧
      p.x*w.den ≤ ((w.scene.print i).x+(w.scene.print i).radius)*p.den ∧
    ((w.scene.print i).y-(w.scene.print i).radius)*p.den ≤ p.y*w.den ∧
      p.y*w.den ≤ ((w.scene.print i).y+(w.scene.print i).radius)*p.den := by
  have z := Int.mul_nonneg (Int.le_of_lt (ph.2.1 i)) (Int.le_of_lt hp)
  unfold diskAt at h
  dsimp only at h
  have orderX := diskAxis z h
  rw [Int.add_comm] at h
  have orderY := diskAxis z h
  simp only [Int.sub_mul, Int.add_mul]
  omega

private theorem cutLeft {d : Int} {p : Point} {a k : Int}
    (hd : 0 ≤ d) (hp : 0 ≤ p.den) (h : p.x ≤ k*p.den) (b : k*d ≤ a) :
    p.x*d ≤ a*p.den := by
  have o := Int.mul_le_mul_of_nonneg_right h hd
  have u := Int.mul_le_mul_of_nonneg_right b hp
  have m : (k*p.den)*d = (k*d)*p.den := by ac_rfl
  rw [m] at o
  exact Int.le_trans o u

private theorem cutRight {d : Int} {p : Point} {a k : Int}
    (hd : 0 ≤ d) (hp : 0 ≤ p.den) (h : k*p.den ≤ p.x) (b : a ≤ k*d) :
    a*p.den ≤ p.x*d := by
  have o := Int.mul_le_mul_of_nonneg_right h hd
  have u := Int.mul_le_mul_of_nonneg_right b hp
  have m : (k*p.den)*d = (k*d)*p.den := by ac_rfl
  rw [m] at o
  exact Int.le_trans u o

theorem certifyIn {e : Evidence} {w : World} {i : Fin 4} {l r : Fin 3} {k : Int}
    (obs : Admits e w) (ph : Physical w)
    (a : leftGuard e i l k) (b : rightGuard e i r k) : Hidden w i := by
  intro p hp disk
  have coord := diskSquare ph hp disk
  have d := Int.le_of_lt obs.1
  have cost := Int.le_of_lt hp
  have v := obs.2.2.2 i
  have lx := subBand v.1 v.2.2
  have ly := subBand v.2.1 v.2.2
  have ux := addBand v.1 v.2.2
  have uy := addBand v.2.1 v.2.2
  by_cases h : p.x ≤ k*p.den
  · have c := obs.2.2.1 l 0
    exact ⟨l,0,(obs.2.1 l).symm.trans a.1, ⟨
      Int.le_trans (Int.mul_le_mul_of_nonneg_right (leBand d c.1 lx a.2.1) cost) coord.1,
      cutLeft d cost h (leBand d (constBand w.den k) c.2.2.1 a.2.2.2.2),
      Int.le_trans (Int.mul_le_mul_of_nonneg_right (leBand d c.2.1 ly a.2.2.1) cost) coord.2.2.1,
      Int.le_trans coord.2.2.2 (Int.mul_le_mul_of_nonneg_right (leBand d uy c.2.2.2 a.2.2.2.1) cost)⟩⟩
  · have c := obs.2.2.1 r 0
    exact ⟨r,0,(obs.2.1 r).symm.trans b.1, ⟨
      cutRight d cost (by omega) (leBand d c.1 (constBand w.den k) b.2.2.2.2),
      Int.le_trans coord.2.1 (Int.mul_le_mul_of_nonneg_right (leBand d ux c.2.2.1 b.2.1) cost),
      Int.le_trans (Int.mul_le_mul_of_nonneg_right (leBand d c.2.1 ly b.2.2.1) cost) coord.2.2.1,
      Int.le_trans coord.2.2.2 (Int.mul_le_mul_of_nonneg_right (leBand d uy c.2.2.2 b.2.2.2.1) cost)⟩⟩

theorem witnessInside {e : Evidence} {w : World} {i : Fin 4} {x y : Int}
    (obs : Admits e w) (fit : witnessIn e i x y) : diskAt w i ⟨1,x,y⟩ := by
  have d := Int.le_of_lt obs.1
  have dd := Int.mul_pos obs.1 obs.1
  have z := obs.2.2.2 i
  have dx := subBand (constBand w.den x) z.1
  have dy := subBand (constBand w.den y) z.2.1
  have result := ltBand dd
    (addBand (mulBand d d dx dx) (mulBand d d dy dy))
    (mulBand d d z.2.2 z.2.2) fit
  unfold diskAt
  simp only [Int.mul_one]
  exact Int.le_of_lt result

theorem certifyOut {e : Evidence} {w : World} {i : Fin 4} {x y : Int}
    (obs : Admits e w) (fit : witnessIn e i x y)
    (clear : ∀ c r, missRect e c r x y) : ¬ Hidden w i := by
  intro full
  obtain ⟨c,r,on,inside⟩ := full ⟨1,x,y⟩ (by change 0 < (1 : Int); decide) (witnessInside obs fit)
  have four := obs.2.2.1 c r
  have key := obs.2.1 c
  have xx := constBand w.den x
  have yy := constBand w.den y
  unfold rectAt at inside
  simp only [Int.mul_one] at inside
  rcases clear c r with off | west | east | south | north
  · have impossible := off.symm.trans (key.trans on)
    contradiction
  · exact (Int.not_lt.mpr inside.1) (ltBand obs.1 xx four.1 west)
  · exact (Int.not_lt.mpr inside.2.1) (ltBand obs.1 four.2.2.1 xx east)
  · exact (Int.not_lt.mpr inside.2.2.1) (ltBand obs.1 yy four.2.1 south)
  · exact (Int.not_lt.mpr inside.2.2.2) (ltBand obs.1 four.2.2.2 yy north)

end Overspray
