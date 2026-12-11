import Spec

namespace Headland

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

theorem targetFits {w : Site} {s : Source} (h : w.fits s) (k : Fin 2) :
    (s.target k).contains w.scale (w.target k) := by
  unfold Site.target Source.target
  rw [h.2.1, h.2.2.1]
  exact h.2.2.2.1 s.bellBehind s.threePins k

theorem measuredTerminal {a b t : Point} {A B T : PointBand} {s : Int}
    (positive : 0 ≤ s) (ha : A.contains s a) (hb : B.contains s b)
    (ht : T.contains s t) :
    (terminalBand A B T).contains (s * s) (terminal a b t) := by
  exact bandAdd
    (bandMul positive positive (bandSub hb.1 ha.1) (bandSub hb.1 ht.1))
    (bandMul positive positive (bandSub hb.2 ha.2) (bandSub hb.2 ht.2))

theorem measuredSquaredDistance {p t : Point} {P T : PointBand} {s : Int}
    (positive : 0 ≤ s) (hp : P.contains s p) (ht : T.contains s t) :
    (squaredDistanceBand P T).contains (s * s) (lengthSquared t p) :=
  let dx := bandSub hp.1 ht.1
  let dy := bandSub hp.2 ht.2
  bandAdd (bandMul positive positive dx dx) (bandMul positive positive dy dy)

theorem measuredCloser {p q t : Point} {P Q T : PointBand} {s : Int}
    (positive : 0 < s) (hp : P.contains s p) (hq : Q.contains s q)
    (ht : T.contains s t) (gap : (squaredDistanceBand P T).hi < (squaredDistanceBand Q T).lo) :
    lengthSquared t p < lengthSquared t q := by
  exact Int.lt_of_le_of_lt (measuredSquaredDistance (Int.le_of_lt positive) hp ht).2
    (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right gap (Int.mul_pos positive positive))
      (measuredSquaredDistance (Int.le_of_lt positive) hq ht).1)

private theorem squareNonneg (v : Int) : 0 ≤ v * v := by
  by_cases h : 0 ≤ v
  · exact Int.mul_nonneg h h
  · have hn : v ≤ 0 := by omega
    exact Int.mul_nonneg_of_nonpos_of_nonpos hn hn

theorem lengthNonneg (a b : Point) : 0 ≤ lengthSquared a b := by
  unfold lengthSquared
  exact Int.add_nonneg (squareNonneg _) (squareNonneg _)

theorem approachFromNegative {a b t : Point} (g : terminal a b t < 0) :
    LegApproaches a b t := by
  intro n i j hn hi hij hj
  have f := Int.mul_neg_of_pos_of_neg hn g
  have h : 0 ≤ 2*n-i-j := by omega
  have p := Int.mul_nonneg h (lengthNonneg a b)
  unfold comparison
  omega

theorem rejectsFromPositive {a b t : Point} (g : 0 < terminal a b t) :
    ¬ LegApproaches a b t := by
  intro h
  let r := lengthSquared a b
  have hr : 0 ≤ r := lengthNonneg a b
  have strict := h (r+1) r (r+1) (by omega) hr (by omega) (by omega)
  have coefficient : 2*(r+1)-r-(r+1) = 1 := by omega
  unfold comparison at strict
  rw [coefficient, Int.one_mul] at strict
  have one : 1 ≤ terminal a b t := by omega
  have bound := Int.mul_le_mul_of_nonneg_left one (by omega : 0 ≤ r+1)
  rw [Int.mul_one] at bound
  change 2*((r+1)*terminal a b t)-r < 0 at strict
  omega

theorem measuredApproach {a b t : Point} {A B T : PointBand} {s : Int}
    (p : 0 < s) (ha : A.contains s a) (hb : B.contains s b)
    (ht : T.contains s t) (g : (terminalBand A B T).hi < 0) :
    LegApproaches a b t :=
  approachFromNegative (
    Int.lt_of_le_of_lt (measuredTerminal (Int.le_of_lt p) ha hb ht).2
      (Int.mul_neg_of_neg_of_pos g (Int.mul_pos p p)))

theorem measuredRejects {a b t : Point} {A B T : PointBand} {s : Int}
    (p : 0 < s) (ha : A.contains s a) (hb : B.contains s b)
    (ht : T.contains s t) (g : 0 < (terminalBand A B T).lo) :
    ¬ LegApproaches a b t :=
  rejectsFromPositive (
    Int.lt_of_lt_of_le (Int.mul_pos g (Int.mul_pos p p))
      (measuredTerminal (Int.le_of_lt p) ha hb ht).1)

end Headland
