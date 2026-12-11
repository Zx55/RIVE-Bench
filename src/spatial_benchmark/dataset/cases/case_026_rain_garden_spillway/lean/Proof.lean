import Spec

namespace Spillway

private theorem squareNonnegative (n : Int) : 0 ≤ n * n := by
  by_cases h : 0 ≤ n
  · exact Int.mul_nonneg h h
  · have hn : n ≤ 0 := by omega
    exact Int.mul_nonneg_of_nonpos_of_nonpos hn hn

/-- The horizontal downhill vector maximizes the fall among equal-length vectors. -/
theorem deepestDirection (gx gy vx vy : Int)
    (equalLength : vx * vx + vy * vy = gx * gx + gy * gy) :
    gx * vx + gy * vy ≤ gx * gx + gy * gy := by
  have sqx := squareNonnegative (gx - vx)
  have sqy := squareNonnegative (gy - vy)
  simp only [Int.sub_mul, Int.mul_sub] at sqx sqy
  rw [Int.mul_comm vx gx] at sqx
  rw [Int.mul_comm vy gy] at sqy
  omega

/-- At rational time `num/den` strictly before the curb, both coordinates remain
strictly inside the rectangular plane. No unseen earlier boundary can win. -/
theorem strictlyBeforeBlue {w : World} (valid : ReachableCurb w)
    {num den : Int} (hd : 0 < den) (hn : 0 ≤ num)
    (early : num * w.gy < den * (w.curb - w.startY)) :
    0 < den * w.startX + num * w.gx ∧
    den * w.startX + num * w.gx < den * w.width ∧
    0 < den * w.startY + num * w.gy ∧
    den * w.startY + num * w.gy < den * w.curb := by
  rcases valid with ⟨gx, gy, startX, startY, _, endX⟩
  have rightA := Int.mul_lt_mul_of_pos_right early gx
  have rightB := Int.mul_lt_mul_of_pos_left endX hd
  have x1 : (den * w.startX + num * w.gx) * w.gy < (den * w.width) * w.gy := by
    simp only [hitX] at rightB
    simp only [Int.mul_add, Int.add_mul, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at *
    omega
  have x2 := Int.lt_of_mul_lt_mul_left
    (by simpa only [Int.mul_comm w.gy] using x1) (Int.le_of_lt gy)
  have y := early
  rw [Int.mul_sub] at y
  have xpositive := Int.mul_pos hd startX
  have ypositive := Int.mul_pos hd startY
  have xmove := Int.mul_nonneg hn (Int.le_of_lt gx)
  have ymove := Int.mul_nonneg hn (Int.le_of_lt gy)
  omega

/-- The analytically derived time reaches exactly the curb, with x strictly interior. -/
theorem blueEndpoint {w : World} (valid : ReachableCurb w) :
    0 < w.curb - w.startY ∧
    w.gy * w.startY + (w.curb - w.startY) * w.gy = w.gy * w.curb ∧
    0 < hitX w ∧ hitX w < w.width * w.gy := by
  rcases valid with ⟨gx, gy, x, _, y, xmax⟩
  have positive : 0 < w.curb - w.startY := by omega
  have hx := Int.mul_pos x gy
  have dx := Int.mul_pos positive gx
  have hy : w.gy * w.startY + (w.curb - w.startY) * w.gy = w.gy * w.curb := by
    rw [Int.sub_mul, Int.mul_comm w.startY w.gy, Int.mul_comm w.curb w.gy]
    omega
  exact ⟨positive, hy, by dsimp only [hitX]; omega, xmax⟩

theorem certifiedRange {e : Evidence} {s : Int} {w : World}
    (hs : 0 < s) (ok : Certified e) (seen : Fits e s w) :
    ReachableCurb w ∧
    (e.encounter.lo * s) * w.gy ≤ hitX w ∧ hitX w ≤ (e.encounter.hi * s) * w.gy := by
  rcases ok with ⟨gx0, gy0, x0, y0, yshort, xshort, hxlo, hxhi, lower, upper⟩
  have spos := Int.le_of_lt hs
  have gx := Int.lt_of_lt_of_le (Int.mul_pos gx0 hs) seen.gx.1
  have gy := Int.lt_of_lt_of_le (Int.mul_pos gy0 hs) seen.gy.1
  have startX := Int.lt_of_lt_of_le (Int.mul_pos x0 hs) seen.startX.1
  have startY := Int.lt_of_lt_of_le (Int.mul_pos y0 hs) seen.startY.1
  have hyshort := Int.mul_lt_mul_of_pos_right yshort hs
  have sy : w.startY < w.curb := by
    have a := seen.startY.2
    have b := seen.curb.1
    omega
  have minRun : (e.curb.lo - e.startY.hi) * s ≤ w.curb - w.startY := by
    have a := seen.startY.2
    have b := seen.curb.1
    rw [Int.sub_mul]
    omega
  have maxRun : w.curb - w.startY ≤ (e.curb.hi - e.startY.lo) * s := by
    have a := seen.startY.1
    have b := seen.curb.2
    rw [Int.sub_mul]
    omega
  have run0 : 0 ≤ w.curb - w.startY := by omega
  have minStep := Int.mul_le_mul minRun seen.gx.1
    (Int.mul_nonneg (Int.le_of_lt gx0) spos) run0
  have maxStep := Int.mul_le_mul maxRun seen.gx.2
    (Int.le_of_lt gx) (Int.le_trans run0 maxRun)

  have lo0 : 0 ≤ (e.encounter.lo - e.startX.lo) * s :=
    Int.mul_nonneg (by omega) spos
  have hi0 : 0 ≤ (e.encounter.hi - e.startX.hi) * s :=
    Int.mul_nonneg (by omega) spos
  have lo1 := Int.mul_le_mul_of_nonneg_left seen.gy.2 lo0
  have hi1 := Int.mul_le_mul_of_nonneg_left seen.gy.1 hi0
  have hlow := Int.mul_le_mul_of_nonneg_right lower (Int.mul_nonneg spos spos)
  have hhigh := Int.mul_le_mul_of_nonneg_right upper (Int.mul_nonneg spos spos)
  have xlow := Int.mul_le_mul_of_nonneg_right seen.startX.1 (Int.le_of_lt gy)
  have xhigh := Int.mul_le_mul_of_nonneg_right seen.startX.2 (Int.le_of_lt gy)
  have left : (e.encounter.lo * s) * w.gy ≤ hitX w := by
    dsimp only [hitX]
    simp only [Int.sub_mul, Int.mul_sub, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at *
    omega
  have right : hitX w ≤ (e.encounter.hi * s) * w.gy := by
    dsimp only [hitX]
    simp only [Int.sub_mul, Int.mul_sub, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at *
    omega
  have endA := Int.mul_lt_mul_of_pos_right (Int.mul_lt_mul_of_pos_right xshort hs) gy
  have endB := Int.mul_le_mul_of_nonneg_right seen.width.1 (Int.le_of_lt gy)
  exact ⟨⟨gx, gy, startX, startY, sy, by omega⟩, left, right⟩

theorem includesFromRGB {e : Evidence} {s : Int} {w : World} {i : Fin 4}
    (hs : 0 < s) (ok : Certified e) (seen : Fits e s w) (win : Inside e i) :
    OpensAt w i := by
  obtain ⟨valid, hmin, hmax⟩ := certifiedRange hs ok seen
  obtain ⟨left, right⟩ := seen.mouth i
  have gp := valid.2.1
  have lowA := Int.mul_le_mul_of_nonneg_right left.2 (Int.le_of_lt gp)
  have lowB := Int.mul_lt_mul_of_pos_right (Int.mul_lt_mul_of_pos_right win.1 hs) gp
  have highA := Int.mul_lt_mul_of_pos_right (Int.mul_lt_mul_of_pos_right win.2 hs) gp
  have highB := Int.mul_le_mul_of_nonneg_right right.1 (Int.le_of_lt gp)
  exact ⟨valid, by omega, by omega⟩

theorem rejectsBeforeRGB {e : Evidence} {s : Int} {w : World} {i : Fin 4}
    (hs : 0 < s) (ok : Certified e) (seen : Fits e s w) (miss : OutsideLeft e i) :
    ¬ OpensAt w i := by
  obtain ⟨valid, _, maximum⟩ := certifiedRange hs ok seen
  have gp := valid.2.1
  have lt := Int.mul_lt_mul_of_pos_right (Int.mul_lt_mul_of_pos_right miss hs) gp
  have bound := Int.mul_le_mul_of_nonneg_right (seen.mouth i).1.1 (Int.le_of_lt gp)
  rintro ⟨_, passed, _⟩
  omega

theorem rejectsAfterRGB {e : Evidence} {s : Int} {w : World} {i : Fin 4}
    (hs : 0 < s) (ok : Certified e) (seen : Fits e s w) (miss : OutsideRight e i) :
    ¬ OpensAt w i := by
  obtain ⟨valid, minimum, _⟩ := certifiedRange hs ok seen
  have gp := valid.2.1
  have lt := Int.mul_lt_mul_of_pos_right (Int.mul_lt_mul_of_pos_right miss hs) gp
  have bound := Int.mul_le_mul_of_nonneg_right (seen.mouth i).2.2 (Int.le_of_lt gp)
  rintro ⟨_, _, passed⟩
  omega

#print axioms deepestDirection
#print axioms strictlyBeforeBlue
#print axioms blueEndpoint
#print axioms certifiedRange

end Spillway
