import Spec

namespace CrossingRail

open SpatialProofs

theorem squareAdd (a b : Int) : sq (a+b) = sq a + sq b + 2*(a*b) := by
  unfold sq
  simp only [Int.add_mul, Int.mul_add]
  rw [Int.mul_comm b a]
  omega

theorem dotAtNearest (m : Motion) :
    nearestX m * speedX m + nearestY m * speedY m = 0 := by
  unfold nearestX nearestY
  simp only [Int.sub_mul]
  have add₁ : timeNum m * speedX m * speedX m + timeNum m * speedY m * speedY m =
      timeNum m * timeDen m := by
    unfold timeDen sq
    simp only [Int.mul_add, Int.mul_assoc]
  have add₂ : m.firstX * timeDen m * speedX m + m.firstY * timeDen m * speedY m =
      timeDen m * timeNum m := by
    unfold timeNum
    simp only [Int.mul_add, ← Int.mul_assoc]
    rw [Int.mul_comm m.firstX (timeDen m), Int.mul_comm m.firstY (timeDen m)]
  have commute := Int.mul_comm (timeNum m) (timeDen m)
  omega

theorem squareNonneg (a : Int) : 0 ≤ sq a := by
  unfold sq
  by_cases nonneg : 0 ≤ a
  · exact Int.mul_nonneg nonneg nonneg
  · exact Int.mul_nonneg_of_nonpos_of_nonpos (by omega) (by omega)

theorem nondecreasingFromOrthogonal (a b u v shift : Int) (h : a*u+b*v=0) :
    sq a+sq b ≤ sq (a+shift*u)+sq (b+shift*v) := by
  have cross : a*(shift*u)+b*(shift*v)=0 := by
    calc
      a*(shift*u)+b*(shift*v) = shift*(a*u+b*v) := by
        simp only [Int.mul_add, ← Int.mul_assoc]
        rw [Int.mul_comm a shift, Int.mul_comm b shift]
      _ = 0 := by rw [h, Int.mul_zero]
  rw [squareAdd, squareAdd]
  have x := squareNonneg (shift*u)
  have y := squareNonneg (shift*v)
  omega

theorem closestAtRatio (m : Motion) (advance scale : Int) :
    sq (scale*nearestX m)+sq (scale*nearestY m) ≤
      sq (scale*nearestX m+advance*speedX m) +
      sq (scale*nearestY m+advance*speedY m) := by
  apply nondecreasingFromOrthogonal
  simp only [Int.mul_assoc, ← Int.mul_add]
  rw [dotAtNearest, Int.mul_zero]

theorem boundedAdd {a b : Interval} {x y : Int} (hx : a.Contains x) (hy : b.Contains y) :
    (addI a b).Contains (x+y) := by
  unfold Interval.Contains at hx hy
  change a.lo+b.lo ≤ x+y ∧ x+y ≤ a.hi+b.hi
  omega

theorem boundedSub {a b : Interval} {x y : Int} (hx : a.Contains x) (hy : b.Contains y) :
    (subI a b).Contains (x-y) := by
  unfold Interval.Contains at hx hy
  change a.lo-b.hi ≤ x-y ∧ x-y ≤ a.hi-b.lo
  omega

theorem boundedMul {a b : Interval} {x y : Int} (hx : a.Contains x) (hy : b.Contains y)
    (ax : 0 ≤ a.lo) (by₀ : 0 ≤ b.lo) :
    (mulI a b).Contains (x*y) := by
  have xp : 0 ≤ x := by have := hx.1; omega
  have yh : 0 ≤ b.hi := by have := hy.1; have := hy.2; omega
  have low₁ := Int.mul_le_mul_of_nonneg_left hy.1 ax
  have low₂ := Int.mul_le_mul_of_nonneg_right hx.1 (show 0 ≤ y by have := hy.1; omega)
  have high₁ := Int.mul_le_mul_of_nonneg_left hy.2 xp
  have high₂ := Int.mul_le_mul_of_nonneg_right hx.2 yh
  exact ⟨Int.le_trans low₁ low₂, Int.le_trans high₁ high₂⟩

theorem boundsOf (e : Evidence) (w : World) (h : Admits e w) :
    (pRange e).Contains (timeNum w.marks) ∧ (dRange e).Contains (timeDen w.marks) ∧
      (xRange e).Contains (nearestX w.marks) ∧ (yRange e).Contains (nearestY w.marks) := by
  obtain ⟨x₀,y₀,x₁,y₁,xp,yp,up,vp,_⟩ := h
  have u : (ux e).Contains (speedX w.marks) := boundedSub x₀ x₁
  have v : (uy e).Contains (speedY w.marks) := boundedSub y₀ y₁
  have p : (pRange e).Contains (timeNum w.marks) :=
    boundedAdd (boundedMul x₀ u xp up) (boundedMul y₀ v yp vp)
  have d : (dRange e).Contains (timeDen w.marks) :=
    boundedAdd (boundedMul u u up up) (boundedMul v v vp vp)
  have p0 : 0 ≤ (pRange e).lo := Int.add_nonneg (Int.mul_nonneg xp up) (Int.mul_nonneg yp vp)
  have d0 : 0 ≤ (dRange e).lo := Int.add_nonneg (Int.mul_nonneg up up) (Int.mul_nonneg vp vp)
  exact ⟨p,d,
    boundedSub (boundedMul p u p0 up) (boundedMul x₀ d xp d0),
    boundedSub (boundedMul p v p0 vp) (boundedMul y₀ d yp d0)⟩

theorem remainsGoverned (e : Evidence) (w : World) (h : Admits e w) (ok : safeTime e) :
    onRemaining w.marks := by
  obtain ⟨p,d,x,y⟩ := boundsOf e w h
  obtain ⟨den,after,endX,endY⟩ := ok
  have east := Int.mul_le_mul_of_nonneg_left d.1 (by decide : (0 : Int) ≤ 3450)
  have north := Int.mul_le_mul_of_nonneg_left d.1 (by decide : (0 : Int) ≤ 3800)
  unfold onRemaining
  unfold Interval.Contains at p d x y
  omega

theorem selected (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (time : safeTime e) (point : markedInside e choice) : outcome w choice := by
  have onRail := remainsGoverned e w h time
  obtain ⟨_,d,x,y⟩ := boundsOf e w h
  have pl := h.2.2.2.2.2.2.2.2 choice
  have left : (w.floor choice).west ≤ (e.floor choice).west+12 := pl.1.2
  have right : (e.floor choice).east-12 ≤ (w.floor choice).east := pl.2.1.1
  have down : (w.floor choice).south ≤ (e.floor choice).south+12 := pl.2.2.1.2
  have up : (e.floor choice).north-12 ≤ (w.floor choice).north := pl.2.2.2.1
  let k := timeDen w.marks + timeDen w.marks
  have kpos : 0 ≤ k := by have := onRail.1; dsimp [k]; omega
  have span : (addI (dRange e) (dRange e)).Contains k := boundedAdd d d
  have wa := axisUpper (n := (e.floor choice).west + 12) span
  have ea := axisUpper (n := -((e.floor choice).east - 12)) span
  have sa := axisUpper (n := (e.floor choice).south + 12) span
  have na := axisUpper (n := -((e.floor choice).north - 12)) span
  have wl := Int.mul_le_mul_of_nonneg_right left kpos
  have er := Int.mul_le_mul_of_nonneg_right right kpos
  have sl := Int.mul_le_mul_of_nonneg_right down kpos
  have nr := Int.mul_le_mul_of_nonneg_right up kpos
  unfold markedInside at point
  dsimp only at point
  rw [Int.neg_mul] at ea na
  unfold Interval.Contains at x y
  refine ⟨onRail, ?_⟩
  change (w.floor choice).west*k < nearestX w.marks ∧ nearestX w.marks < (w.floor choice).east*k ∧
    (w.floor choice).south*k < nearestY w.marks ∧ nearestY w.marks < (w.floor choice).north*k
  omega

theorem incompatible (e : Evidence) (w : World) (win other : Mark) (h : Admits e w)
    (winner : outcome w win) (space : disjointX (e.floor win) (e.floor other)) :
    ¬ outcome w other := by
  intro rival
  have wNear := h.2.2.2.2.2.2.2.2 win
  have oNear := h.2.2.2.2.2.2.2.2 other
  let d := timeDen w.marks + timeDen w.marks
  have dpos : 0 ≤ d := by have := winner.1.1; dsimp [d]; omega
  have wlow : (w.floor win).west*d < nearestX w.marks := winner.2.1
  have whigh : nearestX w.marks < (w.floor win).east*d := winner.2.2.1
  have olow : (w.floor other).west*d < nearestX w.marks := rival.2.1
  have ohigh : nearestX w.marks < (w.floor other).east*d := rival.2.2.1
  rcases space with le | ge
  · have low : (e.floor other).west-12 ≤ (w.floor other).west := oNear.1.1
    have high : (w.floor win).east ≤ (e.floor win).east+12 := wNear.2.1.2
    have side : (w.floor win).east ≤ (w.floor other).west := by omega
    have gap := Int.mul_le_mul_of_nonneg_right side dpos
    omega
  · have low : (e.floor win).west-12 ≤ (w.floor win).west := wNear.1.1
    have high : (w.floor other).east ≤ (e.floor other).east+12 := oNear.2.1.2
    have side : (w.floor other).east ≤ (w.floor win).west := by omega
    have gap := Int.mul_le_mul_of_nonneg_right side dpos
    omega

end CrossingRail
