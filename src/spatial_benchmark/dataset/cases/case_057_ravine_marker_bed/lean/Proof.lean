import Spec

namespace Ravine

theorem bandAdd {a b : Band} {s x y : Int}
    (hx : a.contains s x) (hy : b.contains s y) :
    (a.add b).contains s (x + y) := by
  unfold Band.contains Band.add at *
  simp only [Int.add_mul]
  omega

theorem bandSub {a b : Band} {s x y : Int}
    (hx : a.contains s x) (hy : b.contains s y) :
    (a.sub b).contains s (x - y) := by
  unfold Band.contains Band.sub at *
  simp only [Int.sub_mul]
  omega

private theorem byFactor {l x h v : Int} (hx : l ≤ x ∧ x ≤ h) :
    min (l * v) (h * v) ≤ x * v ∧ x * v ≤ max (l * v) (h * v) := by
  by_cases p : 0 ≤ v
  · have a := Int.mul_le_mul_of_nonneg_right hx.1 p
    have b := Int.mul_le_mul_of_nonneg_right hx.2 p
    omega
  · have pn : v ≤ 0 := by omega
    have a := Int.mul_le_mul_of_nonpos_right hx.1 pn
    have b := Int.mul_le_mul_of_nonpos_right hx.2 pn
    omega

private theorem corners {al a ah bl b bh : Int}
    (ha : al ≤ a ∧ a ≤ ah) (hb : bl ≤ b ∧ b ≤ bh) :
    min (min (al * bl) (al * bh)) (min (ah * bl) (ah * bh)) ≤ a * b ∧
    a * b ≤ max (max (al * bl) (al * bh)) (max (ah * bl) (ah * bh)) := by
  have a₁ := byFactor ha (v := b)
  have b₁ := byFactor hb (v := al)
  have b₂ := byFactor hb (v := ah)
  simp only [Int.mul_comm bl al, Int.mul_comm bh al, Int.mul_comm b al] at b₁
  simp only [Int.mul_comm bl ah, Int.mul_comm bh ah, Int.mul_comm b ah] at b₂
  omega

private theorem minOfScaled (a b s : Int) (hs : 0 ≤ s) :
    min a b * s = min (a * s) (b * s) := by
  by_cases hab : a ≤ b
  · rw [Int.min_eq_left hab, Int.min_eq_left (Int.mul_le_mul_of_nonneg_right hab hs)]
  · have hba : b ≤ a := by omega
    rw [Int.min_eq_right hba, Int.min_eq_right (Int.mul_le_mul_of_nonneg_right hba hs)]

private theorem maxOfScaled (a b s : Int) (hs : 0 ≤ s) :
    max a b * s = max (a * s) (b * s) := by
  by_cases hab : a ≤ b
  · rw [Int.max_eq_right hab, Int.max_eq_right (Int.mul_le_mul_of_nonneg_right hab hs)]
  · have hba : b ≤ a := by omega
    rw [Int.max_eq_left hba, Int.max_eq_left (Int.mul_le_mul_of_nonneg_right hba hs)]

private theorem reassociate (a b s t : Int) :
    a * b * (s * t) = (a * s) * (b * t) := by ac_rfl

theorem bandMul {a b : Band} {s t x y : Int}
    (hs : 0 ≤ s) (ht : 0 ≤ t) (hx : a.contains s x) (hy : b.contains t y) :
    (a.mul b).contains (s * t) (x * y) := by
  unfold Band.contains Band.mul at *
  have hst := Int.mul_nonneg hs ht
  simp only [minOfScaled _ _ _ hst, maxOfScaled _ _ _ hst, reassociate]
  exact corners hx hy

theorem chosenFits {w : Site} {b : Source} (h : w.fits b) :
    b.selected.contains w.scale w.selected := by
  unfold Source.selected Site.selected
  rw [h.2.1]
  cases v : b.selectUpper
  · simpa [v] using h.2.2.1
  · simpa [v] using h.2.2.2.1

theorem measuredHeight {w : Site} {b : Source} {p : Point} {q : PointBand}
    (h : w.fits b) (d : q.contains w.scale p) :
    (heightBand b q).contains (w.scale*w.scale) (heightAt w p) := by
  have positive := Int.le_of_lt h.1
  have plane := chosenFits h
  have unit : (Band.mk 1000 1000).contains w.scale (1000*w.scale) := by
    simp [Band.contains]
  exact bandSub
    (bandSub (bandMul positive positive (bandSub d.2.2 plane.2.2) unit)
      (bandMul positive positive plane.1 d.1))
    (bandMul positive positive plane.2.1 d.2.1)

theorem belowPlane {w : Site} {b : Source} {p : Point} {q : PointBand}
    (h : w.fits b) (d : q.contains w.scale p) (g : (heightBand b q).hi<0) :
    heightAt w p<0 :=
  Int.lt_of_le_of_lt (measuredHeight h d).2 (Int.mul_neg_of_neg_of_pos g (Int.mul_pos h.1 h.1))

theorem abovePlane {w : Site} {b : Source} {p : Point} {q : PointBand}
    (h : w.fits b) (d : q.contains w.scale p) (g : 0<(heightBand b q).lo) :
    0<heightAt w p :=
  Int.lt_of_lt_of_le (Int.mul_pos g (Int.mul_pos h.1 h.1)) (measuredHeight h d).1

theorem crossFromBelow {w : Site} {i : Fin 4}
    (l : heightAt w (w.probes i).left < 0)
    (r : 0 < heightAt w (w.probes i).right) : Crossing w i := by
  refine ⟨heightAt w (w.probes i).right, -heightAt w (w.probes i).left, r, by omega, ?_⟩
  rw [Int.neg_mul, Int.mul_comm (heightAt w (w.probes i).right)]
  omega

theorem crossFromAbove {w : Site} {i : Fin 4}
    (l : 0 < heightAt w (w.probes i).left)
    (r : heightAt w (w.probes i).right < 0) : Crossing w i := by
  refine ⟨-heightAt w (w.probes i).right, heightAt w (w.probes i).left, by omega, l, ?_⟩
  rw [Int.neg_mul, Int.mul_comm (heightAt w (w.probes i).right)]
  omega

theorem noCrossBelow {w : Site} {i : Fin 4}
    (l : heightAt w (w.probes i).left < 0)
    (r : heightAt w (w.probes i).right < 0) : ¬ Crossing w i := by
  intro h
  obtain ⟨a,b,pa,pb,zero⟩ := h
  have m := Int.mul_neg_of_pos_of_neg pa l
  have n := Int.mul_neg_of_pos_of_neg pb r
  omega

theorem noCrossAbove {w : Site} {i : Fin 4}
    (l : 0 < heightAt w (w.probes i).left)
    (r : 0 < heightAt w (w.probes i).right) : ¬ Crossing w i := by
  intro h
  obtain ⟨a,b,pa,pb,zero⟩ := h
  have m := Int.mul_pos pa l
  have n := Int.mul_pos pb r
  omega

end Ravine
