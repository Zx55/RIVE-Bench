import Spec

namespace ParkObscura

theorem nearRefl (x : Int) : near x x := by
  unfold near
  omega

theorem isolatedOpening {d a a₀ s s₀ x x₀ : Int} (hd : 0 < d)
    (real : (d + 2400) * a = d * s + 2400 * x)
    (mark : (d + 2400) * a₀ = d * s₀ + 2400 * x₀)
    (hs : near s s₀) (hx : near x x₀) : near a a₀ := by
  have hdn : 0 ≤ d := by omega
  have hscale : 0 < d + 2400 := by omega
  have slo := Int.mul_le_mul_of_nonneg_left hs.1 hdn
  have shi := Int.mul_le_mul_of_nonneg_left hs.2 hdn
  have xlo := Int.mul_le_mul_of_nonneg_left hx.1 (by decide : (0 : Int) ≤ 2400)
  have xhi := Int.mul_le_mul_of_nonneg_left hx.2 (by decide : (0 : Int) ≤ 2400)
  constructor
  · apply Int.le_of_mul_le_mul_left _ hscale
    rw [real, Int.mul_sub, mark]
    simp only [Int.mul_sub, Int.add_mul] at slo xlo ⊢
    omega
  · apply Int.le_of_mul_le_mul_left _ hscale
    rw [real, Int.mul_add, mark]
    simp only [Int.mul_add, Int.add_mul] at shi xhi ⊢
    omega

theorem inferredOpening (e : Evidence) (w : World) (h : Admits e w) :
    near w.opening e.opening := by
  rcases h with ⟨he,hd,hw,depth,hx,hs,_⟩
  unfold calibrates at he hw
  rw [depth] at hw
  exact isolatedOpening hd hw he hs hx

theorem nearSpot {d a a₀ x x₀ : Int} (hd : 5000 ≤ d)
    (ha : near a a₀) (hx : near x x₀) :
    rayNum a₀ x₀ d - 24*d ≤ rayNum a x d ∧ rayNum a x d ≤ rayNum a₀ x₀ d + 24*d := by
  have adepth : 0 ≤ d + 2400 := by omega
  have alo := Int.mul_le_mul_of_nonneg_right ha.1 adepth
  have ahi := Int.mul_le_mul_of_nonneg_right ha.2 adepth
  have xlo := Int.mul_le_mul_of_nonneg_right hx.1 (by decide : (0 : Int) ≤ 2400)
  have xhi := Int.mul_le_mul_of_nonneg_right hx.2 (by decide : (0 : Int) ≤ 2400)
  simp only [Int.sub_mul, Int.add_mul] at alo ahi xlo xhi
  simp only [Int.mul_add] at alo ahi
  unfold rayNum
  simp only [Int.mul_add]
  omega

theorem visibleSpread (d : Int) (hd : 5000 ≤ d) :
    0 < spotRadiusNum d ∧ spotRadiusNum d ≤ 40*d := by
  unfold spotRadiusNum
  omega

theorem goodBand (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (m : comfortable e choice) : inBand w choice := by
  have found := inferredOpening e w h
  obtain ⟨_,_,_,_,_,_,low,high,positions⟩ := h
  obtain ⟨depth, hd, hx⟩ := positions choice
  have room := nearSpot hd found hx
  have spread := visibleSpread (e.lights choice).depth hd
  have dnon : 0 ≤ (e.lights choice).depth := by omega
  have lo := Int.mul_le_mul_of_nonneg_right low.2 dnon
  have hi := Int.mul_le_mul_of_nonneg_right high.1 dnon
  unfold comfortable at m
  unfold inBand
  dsimp only at m ⊢
  rw [depth]
  simp only [Int.add_mul, Int.sub_mul] at m lo hi
  omega

theorem leftBand (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (m : tooFarLeft e choice) : ¬ inBand w choice := by
  have found := inferredOpening e w h
  obtain ⟨_,_,_,_,_,_,low,_,positions⟩ := h
  obtain ⟨depth, hd, hx⟩ := positions choice
  have room := nearSpot hd found hx
  have spread := visibleSpread (e.lights choice).depth hd
  have dnon : 0 ≤ (e.lights choice).depth := by omega
  have lo := Int.mul_le_mul_of_nonneg_right low.1 dnon
  unfold tooFarLeft at m
  unfold inBand
  dsimp only at m ⊢
  rw [depth]
  simp only [Int.add_mul, Int.sub_mul] at m lo
  omega

theorem rightBand (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (m : tooFarRight e choice) : ¬ inBand w choice := by
  have found := inferredOpening e w h
  obtain ⟨_,_,_,_,_,_,_,high,positions⟩ := h
  obtain ⟨depth, hd, hx⟩ := positions choice
  have room := nearSpot hd found hx
  have spread := visibleSpread (e.lights choice).depth hd
  have dnon : 0 ≤ (e.lights choice).depth := by omega
  have hi := Int.mul_le_mul_of_nonneg_right high.2 dnon
  unfold tooFarRight at m
  unfold inBand
  dsimp only at m ⊢
  rw [depth]
  simp only [Int.add_mul, Int.sub_mul] at m hi
  omega

end ParkObscura
