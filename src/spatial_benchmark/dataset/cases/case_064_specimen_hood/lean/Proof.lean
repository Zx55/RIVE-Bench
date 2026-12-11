import Spec

namespace SpecimenHood

open SpatialProofs (Interval)

theorem strictBands {a b : Interval} {d x y : Int} (hd : 0 < d)
    (ha : inBand a d x) (hb : inBand b d y) (order : a.hi < b.lo) :
    x < y :=
  Int.lt_of_le_of_lt ha.2
    (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right order hd) hb.1)

theorem heightBand {e : Evidence} {w : World} (a : Admits e w) (i : Fin 4) :
    inBand (topBand e i) w.den (top w i) := by
  have h := a.2.2.2.2.2.1
  have t := (a.2.2.2.2.2.2 i).2.2
  unfold top topBand
  rw [t]
  split
  · exact h.2.1
  · exact h.1

theorem belowWhileLifted {w : World} {i : Fin 4} {lift : Int}
    (s : Safe w i) (above : 0 ≤ lift) :
    top w i < w.z.highRoof+lift ∧
    (top w i < w.z.lowRoof+lift ∨ avoidsLowRoof w i) := by
  have h := s.2.2.1
  refine ⟨by omega, ?_⟩
  rcases s.2.2.2 with d | d
  · exact Or.inl (by omega)
  · exact Or.inr d

theorem certifySafe {e : Evidence} {w : World} {i : Fin 4}
    (a : Admits e w) (g : passGuard e i) : Safe w i := by
  rcases a with ⟨hd, hv, hw, hs, hk, hz, hr⟩
  rcases hr i with ⟨hl, hh, _⟩
  have ht : inBand (topBand e i) w.den (top w i) :=
    heightBand ⟨hd,hv,hw,hs,hk,hz,hr⟩ i
  unfold Safe
  refine ⟨strictBands hd hk hl g.1, ?_, strictBands hd ht hz.2.2.2 g.2.2.1, ?_⟩
  · have b := Int.mul_lt_mul_of_pos_right g.2.1 hd
    rw [Int.sub_mul] at b
    have m := hh.2
    have n := hk.2
    omega
  · rcases g.2.2.2 with h | h
    · exact Or.inl (strictBands hd ht hz.2.2.1 h)
    · apply Or.inr
      unfold missLowGuard at h
      unfold avoidsLowRoof
      rw [hv]
      cases hsense : e.reverse
      · simp [hsense] at h ⊢
        exact strictBands hd hs hl h
      · simp [hsense] at h ⊢
        have b := Int.mul_lt_mul_of_pos_right h hd
        rw [Int.sub_mul] at b
        have m := hh.2
        have n := hs.2
        omega

theorem certifyBlock {e : Evidence} {w : World} {i : Fin 4}
    (a : Admits e w) (g : blockGuard e i) : ¬ Safe w i := by
  rcases a with ⟨hd, hv, hw, hs, hk, hz, hr⟩
  rcases hr i with ⟨hl, hh, _⟩
  have ht : inBand (topBand e i) w.den (top w i) :=
    heightBand ⟨hd,hv,hw,hs,hk,hz,hr⟩ i
  have struck := strictBands hd hz.2.2.1 ht g.1
  intro clear
  rcases clear.2.2.2 with c | c
  · omega
  · have guard := g.2
    unfold entersLowGuard at guard
    unfold avoidsLowRoof at c
    rw [hv] at c
    cases hsense : e.reverse
    · simp [hsense] at guard c
      have witness := strictBands hd hl hs guard
      omega
    · simp [hsense] at guard c
      have b := Int.mul_lt_mul_of_pos_right guard hd
      rw [Int.sub_mul] at b
      have m := hh.1
      have n := hs.1
      omega

theorem rightRimWitness (d : Circle) : onDisc d (d.x+d.radius) d.y := by
  unfold onDisc sq
  have r : d.x+d.radius-d.x = d.radius := by omega
  rw [r]
  simp

theorem leftRimWitness (d : Circle) : onDisc d (d.x-d.radius) d.y := by
  unfold onDisc sq
  have r : d.x-d.radius-d.x = -d.radius := by omega
  rw [r, Int.neg_mul_neg]
  simp

theorem strictSquare {a b : Int} (h : a < b) (nonneg : 0 ≤ a) :
    a*a < b*b :=
  Int.lt_of_le_of_lt
    (Int.mul_le_mul_of_nonneg_left (Int.le_of_lt h) nonneg)
    (Int.mul_lt_mul_of_pos_right h (by omega))

theorem discXBound {d : Circle} {x y : Int}
    (radius : 0 ≤ d.radius) (p : onDisc d x y) :
    d.x-d.radius ≤ x ∧ x ≤ d.x+d.radius := by
  unfold onDisc sq at p
  have extra : 0 ≤ (y-d.y)*(y-d.y) := by
    by_cases sign : 0 ≤ y-d.y
    · exact Int.mul_nonneg sign sign
    · have flip : 0 ≤ -(y-d.y) := by omega
      simpa only [Int.neg_mul_neg] using Int.mul_nonneg flip flip
  constructor
  · apply Classical.byContradiction
    intro bad
    have gap : d.radius < d.x-x := by omega
    have bigger := strictSquare gap radius
    have flip : x-d.x = -(d.x-x) := by omega
    rw [flip, Int.neg_mul_neg] at p
    omega
  · apply Classical.byContradiction
    intro bad
    have gap : d.radius < x-d.x := by omega
    have bigger := strictSquare gap radius
    omega

def GeometricallySafe (w : World) (i : Fin 4) : Prop :=
  ∀ x y, onDisc (w.discs i) x y →
    w.skirt < x ∧ x < w.width-w.skirt ∧
    top w i < w.z.highRoof ∧ (lowRegion w x → top w i < w.z.lowRoof)

theorem supportEquivalent {w : World} {i : Fin 4} (physical : Physical w) :
    Safe w i ↔ GeometricallySafe w i := by
  constructor
  · intro safe x y p
    have hr := (physical.2.2.2.2.2.2.2.2.2.2.1 i).1
    have ext := discXBound (Int.le_of_lt hr) p
    refine ⟨Int.lt_of_lt_of_le safe.1 ext.1, Int.lt_of_le_of_lt ext.2 safe.2.1, safe.2.2.1, ?_⟩
    intro region
    rcases safe.2.2.2 with low | high
    · exact low
    · unfold lowRegion at region
      unfold avoidsLowRoof at high
      cases hsense : w.reverse <;> simp [hsense] at high region <;> omega
  · intro geo
    let d := w.discs i
    have left := geo (d.x-d.radius) d.y (leftRimWitness d)
    have right := geo (d.x+d.radius) d.y (rightRimWitness d)
    refine ⟨left.1, right.2.1, right.2.2.1, ?_⟩
    by_cases clearance : top w i < w.z.lowRoof
    · exact Or.inl clearance
    · apply Or.inr
      unfold avoidsLowRoof
      cases hsense : w.reverse
      · simp [hsense]
        change w.step < d.x-d.radius
        apply Classical.byContradiction
        intro fails
        have edge : lowRegion w (d.x-d.radius) := by
          simp [lowRegion, hsense]
          omega
        exact clearance (left.2.2.2 edge)
      · simp [hsense]
        change d.x+d.radius < w.width-w.step
        apply Classical.byContradiction
        intro fails
        have edge : lowRegion w (d.x+d.radius) := by
          simp [lowRegion, hsense]
          omega
        exact clearance (right.2.2.2 edge)

end SpecimenHood
