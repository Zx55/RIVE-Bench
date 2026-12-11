import Spec

namespace StencilShadow

theorem productBounds {a b a0 a1 b0 b1 : Int}
    (al : a0 ≤ a) (au : a ≤ a1) (bl : b0 ≤ b) (bu : b ≤ b1)
    (a0p : 0 ≤ a0) (b0p : 0 ≤ b0) :
    a0*b0 ≤ a*b ∧ a*b ≤ a1*b1 := by
  have ap : 0 ≤ a := by omega
  have bp : 0 ≤ b := by omega
  have a1p : 0 ≤ a1 := by omega
  constructor
  · exact Int.le_trans (Int.mul_le_mul_of_nonneg_left bl a0p) (Int.mul_le_mul_of_nonneg_right al bp)
  · exact Int.le_trans (Int.mul_le_mul_of_nonneg_right au bp) (Int.mul_le_mul_of_nonneg_left bu a1p)

theorem transferBounds (w : Optics) {a b l u : Int}
    (rim : band w.rimMicrons 178000 182000)
    (shift : band w.socketShift 1434 1446)
    (difference : band (1000*w.oldRadius-w.rimMicrons) a b)
    (ap : 0 ≤ a) (lp : 0 ≤ l) (up : 0 ≤ u+1)
    (left : l*182000 ≤ a*1434) (right : b*1446 < (u+1)*178000) :
    band (transfer w) l u := by
  have pos : 0 < w.rimMicrons := by have := rim.1; omega
  have v := productBounds difference.1 difference.2 shift.1 shift.2 ap (by omega)
  have lo := Int.mul_le_mul_of_nonneg_left rim.2 lp
  have hi := Int.mul_le_mul_of_nonneg_left rim.1 up
  constructor
  · exact (Int.le_ediv_iff_mul_le pos).2 (Int.le_trans (Int.le_trans lo left) v.1)
  · have s := (Int.ediv_lt_iff_lt_mul pos).2 (Int.lt_of_le_of_lt v.2 (Int.lt_of_lt_of_le right hi))
    unfold transfer
    omega

theorem upperCenter {w : Optics} (seen : Seen true w) : band (shadowX w) (-526) (-415) := by
  rcases seen with ⟨prev,rim,shift,_,_,_,_⟩
  simp at prev
  have diff : band (1000*w.oldRadius-w.rimMicrons) 85000 95000 := by
    unfold band at *
    omega
  have moved := transferBounds w rim shift diff (l:=669) (u:=771)
    (by decide) (by decide) (by decide) (by decide) (by decide)
  unfold shadowX
  unfold band at *
  omega

theorem lowerCenter {w : Optics} (seen : Seen false w) : band (shadowX w) (-286) (-185) := by
  rcases seen with ⟨prev,rim,shift,_,_,_,_⟩
  simp at prev
  have diff : band (1000*w.oldRadius-w.rimMicrons) 40000 50000 := by
    unfold band at *
    omega
  have moved := transferBounds w rim shift diff (l:=315) (u:=406)
    (by decide) (by decide) (by decide) (by decide) (by decide)
  unfold shadowX
  unfold band at *
  omega

theorem farXNonneg {c : Int} {s : Tile} (h : 0 ≤ s.half) : 0 ≤ farX c s := by
  unfold farX gap
  have a := Int.le_max_left (c-s.x) (s.x-c)
  have b := Int.le_max_right (c-s.x) (s.x-c)
  omega

theorem farYNonneg {s : Tile} (h : 0 ≤ s.half) : 0 ≤ farY s := by
  unfold farY gap
  have a := Int.le_max_left (0-s.y) (s.y-0)
  have b := Int.le_max_right (0-s.y) (s.y-0)
  omega

theorem inside {s : Tile} {c r x y min : Int}
    (sh : 0 ≤ s.half) (xr : farX c s ≤ x) (yr : farY s ≤ y)
    (minPos : 0 ≤ min) (rb : min ≤ r)
    (fit : squared x+squared y ≤ squared min) : covered c r s := by
  have a := Int.mul_self_le_mul_self (farXNonneg sh (c:=c)) xr
  have b := Int.mul_self_le_mul_self (farYNonneg sh) yr
  have d := Int.mul_self_le_mul_self minPos rb
  unfold covered squared at *
  omega

theorem outside {s : Tile} {c r x y maxR : Int}
    (xr : x ≤ farX c s) (yr : y ≤ farY s)
    (xp : 0 ≤ x) (yp : 0 ≤ y) (rp : 0 ≤ r) (rb : r ≤ maxR)
    (fail : squared maxR < squared x+squared y) : ¬ covered c r s := by
  have a := Int.mul_self_le_mul_self xp xr
  have b := Int.mul_self_le_mul_self yp yr
  have d := Int.mul_self_le_mul_self rp rb
  unfold covered squared at *
  omega

theorem highAll (w : Optics) (seen : Seen true w) :
    covered (shadowX w) (w.oldRadius-15) w.samples.green ∧
    ¬ covered (shadowX w) (w.oldRadius+15) w.samples.ochre ∧
    ¬ covered (shadowX w) (w.oldRadius+15) w.samples.rust ∧
    ¬ covered (shadowX w) (w.oldRadius+15) w.samples.plum := by
  have c := upperCenter seen
  rcases seen with ⟨prev,_,_,a,b,d,e⟩
  simp at prev
  simp [shape,band] at a b d e c prev
  constructor
  · apply inside (x:=161) (y:=138) (min:=252)
    · omega
    · unfold farX gap; have h : max (shadowX w-w.samples.green.x) (w.samples.green.x-shadowX w) ≤ 87 := Int.max_le.mpr ⟨by omega,by omega⟩; omega
    · unfold farY gap; rw [Int.max_eq_left (by omega)] <;> omega
    · decide
    · omega
    · decide
  constructor
  · apply outside (x:=284) (y:=70) (maxR:=288)
    · unfold farX gap; rw [Int.max_eq_right (by omega)]; omega
    · unfold farY gap
      have h := Int.le_max_left (0-w.samples.ochre.y) (w.samples.ochre.y-0)
      have j := Int.le_max_right (0-w.samples.ochre.y) (w.samples.ochre.y-0)
      omega
    · decide
    · decide
    · omega
    · omega
    · decide
  constructor
  · apply outside (x:=277) (y:=99) (maxR:=288)
    · unfold farX gap; rw [Int.max_eq_left (by omega)]; omega
    · unfold farY gap; rw [Int.max_eq_left (by omega)]; omega
    · decide
    · decide
    · omega
    · omega
    · decide
  · apply outside (x:=0) (y:=301) (maxR:=288)
    · exact farXNonneg (by omega)
    · unfold farY gap; rw [Int.max_eq_right (by omega)]; omega
    · decide
    · decide
    · omega
    · omega
    · decide

theorem lowAll (w : Optics) (seen : Seen false w) :
    ¬ covered (shadowX w) (w.oldRadius+15) w.samples.green ∧
    covered (shadowX w) (w.oldRadius-15) w.samples.ochre ∧
    ¬ covered (shadowX w) (w.oldRadius+15) w.samples.rust ∧
    ¬ covered (shadowX w) (w.oldRadius+15) w.samples.plum := by
  have c := lowerCenter seen
  rcases seen with ⟨prev,_,_,a,b,d,e⟩
  simp at prev
  simp [shape,band] at a b d e c prev
  constructor
  · apply outside (x:=223) (y:=126) (maxR:=243)
    · unfold farX gap; rw [Int.max_eq_left (by omega)]; omega
    · unfold farY gap; rw [Int.max_eq_left (by omega)]; omega
    · decide
    · decide
    · omega
    · omega
    · decide
  constructor
  · apply inside (x:=167) (y:=78) (min:=207)
    · omega
    · unfold farX gap; have h : max (shadowX w-w.samples.ochre.x) (w.samples.ochre.x-shadowX w) ≤ 93 := Int.max_le.mpr ⟨by omega,by omega⟩; omega
    · unfold farY gap; have h : max (0-w.samples.ochre.y) (w.samples.ochre.y-0) ≤ 4 := Int.max_le.mpr ⟨by omega,by omega⟩; omega
    · decide
    · omega
    · decide
  constructor
  · apply outside (x:=500) (y:=0) (maxR:=243)
    · unfold farX gap; rw [Int.max_eq_left (by omega)]; omega
    · exact farYNonneg (by omega)
    · decide
    · decide
    · omega
    · omega
    · decide
  · apply outside (x:=0) (y:=301) (maxR:=243)
    · exact farXNonneg (by omega)
    · unfold farY gap; rw [Int.max_eq_right (by omega)]; omega
    · decide
    · decide
    · omega
    · omega
    · decide

theorem radiusMonotone {c a b : Int} {s : Tile} (pos : 0 ≤ a) (more : a ≤ b)
    (hit : covered c a s) : covered c b s := by
  unfold covered squared at *
  have order := Int.mul_self_le_mul_self pos more
  omega

theorem nominalHigh (w : Optics) (seen : Seen true w) :
    Covered w 0 ∧ ¬ Covered w 1 ∧ ¬ Covered w 2 ∧ ¬ Covered w 3 := by
  have bounds := seen.1.2
  simp [band] at bounds
  rcases highAll w seen with ⟨a,b,c,d⟩
  exact ⟨radiusMonotone (by omega) (by omega) a,
         fun h => b (radiusMonotone (by omega) (by omega) h),
         fun h => c (radiusMonotone (by omega) (by omega) h),
         fun h => d (radiusMonotone (by omega) (by omega) h)⟩

theorem nominalLow (w : Optics) (seen : Seen false w) :
    ¬ Covered w 0 ∧ Covered w 1 ∧ ¬ Covered w 2 ∧ ¬ Covered w 3 := by
  have bounds := seen.1.2
  simp [band] at bounds
  rcases lowAll w seen with ⟨a,b,c,d⟩
  exact ⟨fun h => a (radiusMonotone (by omega) (by omega) h),
         radiusMonotone (by omega) (by omega) b,
         fun h => c (radiusMonotone (by omega) (by omega) h),
         fun h => d (radiusMonotone (by omega) (by omega) h)⟩

end StencilShadow
