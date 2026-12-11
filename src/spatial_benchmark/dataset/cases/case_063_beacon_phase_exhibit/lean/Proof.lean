import Spec

namespace Beacon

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

theorem speedNonneg (r k : Int) : 0 ≤ RelativeSpeed r k := by
  unfold RelativeSpeed
  split <;> omega

theorem gapBound {w : Exhibit} {s : Source} (fit : w.fits s) (i : Fin 4) :
    (s.nextGap i).contains w.scale (w.nextGap i) := by
  unfold Source.nextGap Exhibit.nextGap turnsFurtherToZero
  rw [fit.2.2.1, (fit.2.2.2 i).1]
  split
  · have whole : (Band.mk 360000 360000).contains w.scale (360000*w.scale) := by
      simp [Band.contains]
    exact bandSub whole (fit.2.2.2 i).2
  · exact (fit.2.2.2 i).2

theorem matchingSpeed {w : Exhibit} {s : Source} (fit : w.fits s) (i : Fin 4) :
    w.speed i = s.speed i := by
  unfold Exhibit.speed Source.speed
  rw [fit.2.2.1, (fit.2.2.2 i).1]

theorem coverageBound {w : Exhibit} {s : Source} (fit : w.fits s) (i : Fin 4) :
    (s.coverage i).contains w.scale ((w.speed i)*w.sweep) := by
  unfold Source.coverage
  rw [matchingSpeed fit i]
  have hs : (Band.mk (s.speed i) (s.speed i)).contains 1 (s.speed i) := by simp [Band.contains]
  simpa only [Int.one_mul] using bandMul (by decide : (0:Int) ≤ 1) (Int.le_of_lt fit.1) hs fit.2.1

theorem reachesBefore {r v d : Int} (hr : 0<r) (hd : 0<d) (h : d<r*v) :
    Reaches r v d := by
  exact ⟨d, r, hd, hr, h, by ac_rfl⟩

theorem reachesTooLate {r v d : Int} (hr : 0<r) (h : r*v≤d) :
    ¬ Reaches r v d := by
  intro b
  obtain ⟨p,q,pa,qa,before,meet⟩ := b
  have short := Int.mul_lt_mul_of_pos_left before hr
  have far := Int.mul_le_mul_of_nonneg_left h (Int.le_of_lt qa)
  have commute : r*(q*v) = q*(r*v) := by ac_rfl
  rw [commute, meet] at short
  omega

theorem neverAtZeroRate {v d : Int} (hd : 0<d) : ¬ Reaches 0 v d := by
  intro b
  obtain ⟨p,q,_,qa,_,meet⟩ := b
  have pos := Int.mul_pos qa hd
  simp at meet
  omega

theorem measuredHit {w : Exhibit} {s : Source} (fit : w.fits s) (i : Fin 4)
    (hr : 0<s.speed i) (hd : 0<(s.nextGap i).lo)
    (h : (s.nextGap i).hi < (s.coverage i).lo) :
    Aligns w i := by
  have d := gapBound fit i
  have c := coverageBound fit i
  have pos := Int.lt_of_lt_of_le (Int.mul_pos hd fit.1) d.1
  have guard := Int.mul_lt_mul_of_pos_right h fit.1
  exact reachesBefore (by simpa [matchingSpeed fit i] using hr) pos
    (Int.lt_of_le_of_lt d.2 (Int.lt_of_lt_of_le guard c.1))

theorem measuredMiss {w : Exhibit} {s : Source} (fit : w.fits s) (i : Fin 4)
    (hr : 0<s.speed i) (h : (s.coverage i).hi ≤ (s.nextGap i).lo) :
    ¬ Aligns w i := by
  have d := gapBound fit i
  have c := coverageBound fit i
  have guard := Int.mul_le_mul_of_nonneg_right h (Int.le_of_lt fit.1)
  exact reachesTooLate (by simpa [matchingSpeed fit i] using hr)
    (Int.le_trans c.2 (Int.le_trans guard d.1))

theorem measuredStaticMiss {w : Exhibit} {s : Source} (fit : w.fits s) (i : Fin 4)
    (hr : s.speed i=0) (hd : 0<(s.nextGap i).lo) :
    ¬ Aligns w i := by
  unfold Aligns
  rw [matchingSpeed fit i, hr]
  exact neverAtZeroRate (Int.lt_of_lt_of_le (Int.mul_pos hd fit.1) (gapBound fit i).1)

end Beacon
