import Spec

namespace TideTrough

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

private theorem scaleProductLo {l a b d : Int}
    (h : l ≤ a * b) (hd : 0 ≤ d) : l * (d * d) ≤ (a * d) * (b * d) := by
  have scaled := Int.mul_le_mul_of_nonneg_right h (Int.mul_nonneg hd hd)
  have move : (a * d) * (b * d) = (a * b) * (d * d) := by ac_rfl
  rw [move]
  exact scaled

private theorem scaleProductHi {h a b d : Int}
    (h' : a * b ≤ h) (hd : 0 ≤ d) : (a * d) * (b * d) ≤ h * (d * d) := by
  have scaled := Int.mul_le_mul_of_nonneg_right h' (Int.mul_nonneg hd hd)
  have move : (a * d) * (b * d) = (a * b) * (d * d) := by ac_rfl
  rw [move]
  exact scaled

theorem mulBand {a b : Interval} {d u v : Int} (hd : 0 ≤ d)
    (hu : InBand a d u) (hv : InBand b d v) : InBand (mulI a b) (d * d) (u * v) := by
  let k := mulI a b
  have l₀ : k.lo ≤ a.lo * b.lo := Int.le_trans (Int.min_le_left _ _) (Int.min_le_left _ _)
  have l₁ : k.lo ≤ a.lo * b.hi := Int.le_trans (Int.min_le_left _ _) (Int.min_le_right _ _)
  have l₂ : k.lo ≤ a.hi * b.lo := Int.le_trans (Int.min_le_right _ _) (Int.min_le_left _ _)
  have l₃ : k.lo ≤ a.hi * b.hi := Int.le_trans (Int.min_le_right _ _) (Int.min_le_right _ _)
  have h₀ : a.lo * b.lo ≤ k.hi := Int.le_trans (Int.le_max_left _ _) (Int.le_max_left _ _)
  have h₁ : a.lo * b.hi ≤ k.hi := Int.le_trans (Int.le_max_right _ _) (Int.le_max_left _ _)
  have h₂ : a.hi * b.lo ≤ k.hi := Int.le_trans (Int.le_max_left _ _) (Int.le_max_right _ _)
  have h₃ : a.hi * b.hi ≤ k.hi := Int.le_trans (Int.le_max_right _ _) (Int.le_max_right _ _)
  have lowLeft := affineFloor hv.1 hv.2 (scaleProductLo l₀ hd) (scaleProductLo l₁ hd)
  have lowRight := affineFloor hv.1 hv.2 (scaleProductLo l₂ hd) (scaleProductLo l₃ hd)
  have highLeft := affineCeil hv.1 hv.2 (scaleProductHi h₀ hd) (scaleProductHi h₁ hd)
  have highRight := affineCeil hv.1 hv.2 (scaleProductHi h₂ hd) (scaleProductHi h₃ hd)
  rw [Int.mul_comm (a.lo * d) v] at lowLeft highLeft
  rw [Int.mul_comm (a.hi * d) v] at lowRight highRight
  have lower := affineFloor hu.1 hu.2 lowLeft lowRight
  have upper := affineCeil hu.1 hu.2 highLeft highRight
  rw [Int.mul_comm v u] at lower upper
  exact ⟨lower, upper⟩

private theorem affineInterior {origin slope x lo hi cap : Int}
    (hl : lo ≤ x) (hh : x ≤ hi)
    (atLow : 0 < origin + slope * lo ∧ origin + slope * lo < cap)
    (atHigh : 0 < origin + slope * hi ∧ origin + slope * hi < cap) :
    0 < origin + slope * x ∧ origin + slope * x < cap := by
  have lower := affineFloor (c := slope) hl hh (z := 1 - origin)
    (by have h := atLow.1; omega) (by have h := atHigh.1; omega)
  have upper := affineCeil (c := slope) hl hh (z := cap - 1 - origin)
    (by have h := atLow.2; omega) (by have h := atHigh.2; omega)
  omega

private theorem scaleCorner {w : World} {x y d : Int}
    (h : columnFits w x y) (hd : 0 < d) :
    0 < (1000 * w.intercept)*d + w.slopeX*(x*d) + w.slopeY*(y*d) ∧
      (1000 * w.intercept)*d + w.slopeX*(x*d) + w.slopeY*(y*d) < (1080000*w.den)*d := by
  have b := Int.mul_pos h.1 hd
  have t := Int.mul_lt_mul_of_pos_right h.2 hd
  simpa only [depth, Int.add_mul, Int.mul_assoc] using And.intro b t

/-- The frozen old water depth lies strictly between floor and rim
    at any rational point over the physical square, by affine extrema. -/
theorem wetInterior {w : World} {d x y : Int}
    (h : wetCorners w) (hd : 0 < d)
    (xl : -800*d ≤ x) (xh : x ≤ 800*d)
    (yl : -800*d ≤ y) (yh : y ≤ 800*d) :
    0 < (1000 * w.intercept)*d + w.slopeX*x + w.slopeY*y ∧
      (1000 * w.intercept)*d + w.slopeX*x + w.slopeY*y < (1080000*w.den)*d := by
  have u := affineInterior yl yh (scaleCorner h.1 hd) (scaleCorner h.2.1 hd)
  have v := affineInterior yl yh (scaleCorner h.2.2.1 hd) (scaleCorner h.2.2.2 hd)
  rw [Int.add_right_comm] at u v
  have result := affineInterior xl xh u v
  rw [Int.add_right_comm] at result
  exact result

theorem scaleWitness {s : Interval} {d n : Int} (h : InBand s d n) :
    InBand (scaleI s) d (1000 * n) := by
  exact ⟨by
    change (1000 * s.lo) * d ≤ 1000 * n
    rw [Int.mul_assoc]
    exact Int.mul_le_mul_of_nonneg_left h.1 (by decide),
    by
    change 1000 * n ≤ (1000 * s.hi) * d
    rw [Int.mul_assoc]
    exact Int.mul_le_mul_of_nonneg_left h.2 (by decide)⟩

theorem stretchWitness {s : Interval} {d n : Int} (h : InBand s d n) (hd : 0 ≤ d) :
    InBand s (d * d) (n * d) := by
  unfold InBand
  rw [← Int.mul_assoc, ← Int.mul_assoc s.hi]
  exact ⟨Int.mul_le_mul_of_nonneg_right h.1 hd, Int.mul_le_mul_of_nonneg_right h.2 hd⟩

theorem reachBand {pos slope height : Interval} {x a z d : Int} (hd : 0 ≤ d)
    (p : InBand pos d x) (s : InBand slope d a) (h : InBand height d z) :
    InBand (reach pos slope height) (d * d) ((1000 * x) * d + a * z) :=
  addBand (stretchWitness (scaleWitness p) hd) (mulBand hd s h)

theorem below {a b : Interval} {d x y : Int} (hd : 0 < d) (left : InBand a d x)
    (right : InBand b d y) (gap : a.hi < b.lo) : x < y :=
  Int.lt_of_le_of_lt left.2
    (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right gap hd) right.1)

theorem atMost {a b : Interval} {d x y : Int} (hd : 0 ≤ d) (left : InBand a d x)
    (right : InBand b d y) (gap : a.hi ≤ b.lo) : x ≤ y :=
  Int.le_trans left.2 (Int.le_trans (Int.mul_le_mul_of_nonneg_right gap hd) right.1)

theorem certifyIn {e : Evidence} {w : World} {i : Fin 4}
    (obs : Admits e w) (g : guardedIn e i) : answer w i := by
  have hd : 0 ≤ w.den := by have h := obs.1; omega
  have ds := Int.mul_pos obs.1 obs.1
  have pair := obs.2.2.2.2.2 i
  have x := reachBand hd pair.1.1 obs.2.2.2.1 pair.1.2.2
  have y := reachBand hd pair.1.2.1 obs.2.2.2.2.1 pair.1.2.2
  exact ⟨below ds (stretchWitness (scaleWitness pair.2.1) hd) x g.1,
         below ds (stretchWitness (scaleWitness pair.2.2.1) hd) y g.2.1,
         below ds x (stretchWitness (scaleWitness pair.2.2.2.1) hd) g.2.2.1,
         below ds y (stretchWitness (scaleWitness pair.2.2.2.2) hd) g.2.2.2⟩

theorem certifyOut {e : Evidence} {w : World} {i : Fin 4}
    (obs : Admits e w) (g : guardedOut e i) : ¬ answer w i := by
  have hd : 0 ≤ w.den := by have h := obs.1; omega
  have ds := Int.mul_nonneg hd hd
  have pair := obs.2.2.2.2.2 i
  have x := reachBand hd pair.1.1 obs.2.2.2.1 pair.1.2.2
  have y := reachBand hd pair.1.2.1 obs.2.2.2.2.1 pair.1.2.2
  intro inside
  rcases g with loX | loY | hiX | hiY
  · exact (Int.not_lt.mpr (atMost ds x (stretchWitness (scaleWitness pair.2.1) hd) loX)) inside.1
  · exact (Int.not_lt.mpr (atMost ds y (stretchWitness (scaleWitness pair.2.2.1) hd) loY)) inside.2.1
  · exact (Int.not_lt.mpr (atMost ds (stretchWitness (scaleWitness pair.2.2.2.1) hd) x hiX)) inside.2.2.1
  · exact (Int.not_lt.mpr (atMost ds (stretchWitness (scaleWitness pair.2.2.2.2) hd) y hiY)) inside.2.2.2

end TideTrough
