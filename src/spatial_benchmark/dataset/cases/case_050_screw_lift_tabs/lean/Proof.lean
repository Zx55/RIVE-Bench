import Spec

namespace ScrewLift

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

theorem extendBand {s : Interval} {d n : Int} (h : InBand s d n) (hd : 0 ≤ d) :
    InBand s (d * d) (n * d) := by
  unfold InBand
  rw [← Int.mul_assoc, ← Int.mul_assoc s.hi]
  exact ⟨Int.mul_le_mul_of_nonneg_right h.1 hd, Int.mul_le_mul_of_nonneg_right h.2 hd⟩

theorem below {a b : Interval} {d x y : Int} (hd : 0 < d) (left : InBand a d x)
    (right : InBand b d y) (gap : a.hi < b.lo) : x < y :=
  Int.lt_of_le_of_lt left.2
    (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right gap hd) right.1)

theorem atMost {a b : Interval} {d x y : Int} (hd : 0 ≤ d) (left : InBand a d x)
    (right : InBand b d y) (gap : a.hi ≤ b.lo) : x ≤ y :=
  Int.le_trans left.2 (Int.le_trans (Int.mul_le_mul_of_nonneg_right gap hd) right.1)

theorem lowerBound {e : Evidence} {w : World} {i : Fin 4} (obs : Admits e w) :
    InBand (lowerHeight e i) (w.den * w.den)
      ((360 * ((w.tabs i).bottom - w.radius)) * w.den) :=
  extendBand (scaleBand (by decide) (subBand ((obs.2.2.2.2.2.2.2 i).2.2.2.2.1)
               obs.2.2.2.2.2.1)) (Int.le_of_lt obs.1)

theorem upperBound {e : Evidence} {w : World} {i : Fin 4} (obs : Admits e w) :
    InBand (upperHeight e i) (w.den * w.den)
      ((360 * ((w.tabs i).top + w.radius)) * w.den) :=
  extendBand (scaleBand (by decide) (addBand ((obs.2.2.2.2.2.2.2 i).2.2.2.2.2)
               obs.2.2.2.2.2.1)) (Int.le_of_lt obs.1)

theorem heightBound {e : Evidence} {w : World} {u : Interval} {t : Int}
    (obs : Admits e w) (turn : InBand u w.den t) :
    InBand (heightRange e u) (w.den * w.den) (heightNum w t) := by
  unfold heightRange heightNum
  rw [obs.2.1]
  exact mulBand (Int.le_of_lt obs.1) (scaleBand obs.2.2.1 obs.2.2.2.2.1) turn

theorem certifyIn {e : Evidence} {w : World} {contact : Fin 4 → Prop} {i : Fin 4}
    (obs : Admits e w) (physical : ModelsContact w contact) (g : guardedIn e i) :
    contact i := by
  have tab := obs.2.2.2.2.2.2.2 i
  have step := heightBound obs tab.1
  have d := Int.le_of_lt obs.1
  have d2 := Int.mul_nonneg d d
  exact physical.1 i ⟨
    ⟨Int.le_trans (Int.mul_nonneg g.1 d) tab.1.1,
     Int.le_trans tab.1.2 (Int.mul_le_mul_of_nonneg_right g.2.1 d)⟩,
    below obs.1 tab.2.2.1 obs.2.2.2.2.2.2.1 g.2.2.1,
    below obs.1 obs.2.2.2.2.2.2.1 tab.2.2.2.1 g.2.2.2.1,
    atMost d2 (lowerBound obs) step g.2.2.2.2.1,
    atMost d2 step (upperBound obs) g.2.2.2.2.2⟩

private theorem clipped {e : Evidence} {w : World} {i : Fin 4} {t shift : Int}
    (obs : Admits e w) (a : angular w i t shift) : InBand (turnRange e i shift) w.den t := by
  have tab := obs.2.2.2.2.2.2.2 i
  have center := tab.1
  have span := tab.2.1.2
  unfold InBand at center
  unfold InBand turnRange
  simp only [Int.sub_mul, Int.add_mul]
  unfold angular at a
  omega

private theorem excludesTurn {e : Evidence} {w : World} {i : Fin 4} {t shift : Int}
    (obs : Admits e w) (g : excludes e i shift)
    (s : stroke w t) (a : angular w i t shift) (h : heightPossible w i t) : False := by
  have turn := clipped obs a
  have height := heightBound obs turn
  have d := Int.mul_pos obs.1 obs.1
  unfold heightPossible at h
  rcases g with right | left | low | high
  · have no := Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right right obs.1) turn.1
    exact (Int.not_lt.mpr s.2) no
  · have no := Int.lt_of_le_of_lt turn.2 (Int.mul_lt_mul_of_pos_right left obs.1)
    exact (Int.not_lt.mpr s.1) (by simpa only [Int.zero_mul] using no)
  · have padding : InBand ⟨360, 360⟩ (w.den * w.den) (360 * (w.den * w.den)) :=
      ⟨Int.le_refl _, Int.le_refl _⟩
    have box := subBand (lowerBound (i := i) obs) padding
    have bad := below d height box low
    simp only [Int.mul_sub, Int.sub_mul, Int.mul_assoc] at bad h
    exact (Int.not_lt.mpr h.1) bad
  · have padding : InBand ⟨360, 360⟩ (w.den * w.den) (360 * (w.den * w.den)) :=
      ⟨Int.le_refl _, Int.le_refl _⟩
    have box := addBand (upperBound (i := i) obs) padding
    have bad := below d box height high
    simp only [Int.mul_add, Int.add_mul, Int.mul_assoc] at bad h
    exact (Int.not_lt.mpr h.2) bad

theorem refineBand {a : Interval} {d u q : Int} (hq : 0 ≤ q)
    (h : InBand a d u) : InBand a (d * q) (u * q) := by
  unfold InBand
  rw [← Int.mul_assoc, ← Int.mul_assoc a.hi]
  exact ⟨Int.mul_le_mul_of_nonneg_right h.1 hq, Int.mul_le_mul_of_nonneg_right h.2 hq⟩

theorem centerRefines (w : World) (i : Fin 4) (q : Int) :
    (w.refine q).center i = w.center i * q := by
  unfold World.center World.refine
  by_cases h : w.clockwise <;> simp [h, Int.neg_mul]

theorem refines {e : Evidence} {w : World} {q : Int}
    (obs : Admits e w) (hq : 0 < q) : Admits e (w.refine q) := by
  have n := Int.le_of_lt hq
  refine ⟨Int.mul_pos obs.1 hq, obs.2.1, obs.2.2.1, obs.2.2.2.1,
          refineBand n obs.2.2.2.2.1, refineBand n obs.2.2.2.2.2.1,
          refineBand n obs.2.2.2.2.2.2.1, ?_⟩
  intro i
  have tab := obs.2.2.2.2.2.2.2 i
  refine ⟨?_, refineBand n tab.2.1, refineBand n tab.2.2.1,
          refineBand n tab.2.2.2.1, refineBand n tab.2.2.2.2.1,
          refineBand n tab.2.2.2.2.2⟩
  change InBand _ _ ((w.refine q).center i)
  rw [centerRefines]
  exact refineBand n tab.1

theorem certifyOut {e : Evidence} {w : World} {contact : Fin 4 → Prop} {i : Fin 4}
    (obs : Admits e w) (physical : ModelsContact w contact) (g : guardedOut e i) :
    ¬ contact i := by
  intro hit
  obtain ⟨q, hq, t, range, alias, height⟩ := physical.2 i hit
  rcases alias with left | middle | right
  · exact excludesTurn (refines obs hq) g.1 range left height
  · exact excludesTurn (refines obs hq) g.2.1 range middle height
  · exact excludesTurn (refines obs hq) g.2.2 range right height

theorem midpointModel {w : World} (hw : Physical w) : ModelsContact w (midpointHit w) := by
  constructor
  · intros
    assumption
  · intro i h
    have sp := (hw.2.2.2.2.2 i).2.2.1
    have hd := hw.1
    refine ⟨1, by decide, w.center i, ?_⟩
    have same : w.refine 1 = w := by
      cases w with
      | mk den pitch starts clockwise radius swing tabs =>
        simp only [World.refine, Int.mul_one]
    rw [same]
    have allowed : angular w i (w.center i) 0 := by
      unfold angular
      simp only [Int.zero_mul, Int.add_zero]
      omega
    refine ⟨h.1, Or.inr (Or.inl allowed), ?_⟩
    have pad := Int.mul_nonneg (show 0 ≤ 360 by decide) (Int.mul_nonneg (Int.le_of_lt hd) (Int.le_of_lt hd))
    have band := h.2.2.2
    unfold heightPossible heightOK at *
    simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul, Int.mul_assoc] at *
    omega

end ScrewLift
