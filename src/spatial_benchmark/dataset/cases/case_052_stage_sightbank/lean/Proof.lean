import Spec

namespace Sightbank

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

private theorem scaledBand (n s : Int) : (Band.mk n n).contains s (n * s) := by
  simp [Band.contains]

private theorem signPositive {a : Band} {x s : Int} (h : a.contains s x)
    (hs : 0 < s) (hv : 0 < a.lo) : 0 < x :=
  Int.lt_of_lt_of_le (Int.mul_pos hv hs) h.1

private theorem signNegative {a : Band} {x s : Int} (h : a.contains s x)
    (hs : 0 < s) (hv : a.hi < 0) : x < 0 :=
  Int.lt_of_le_of_lt h.2 (Int.mul_neg_of_neg_of_pos hv hs)

theorem planeEnclosure {s : Int} {q : StripePair} {p : StripeBand} {z t : Int}
    {zb tb : Band}
    (hs : 0 ≤ s) (hq : p.contains s q) (hz : zb.contains s z) (ht : tb.contains s t) :
    (planeBand p zb tb).contains (s * s) (planeAt q z t) :=
  bandAdd
    (bandMul hs hs (bandSub hq.2.2.1 ht) (bandSub hz hq.2.1))
    (bandMul hs hs (bandSub hq.1 ht) (bandSub hq.2.2.2 hz))

theorem changeSlice (q : StripePair) (c z t : Int) :
    planeAt q z t = planeAt q z c + (c - t) * (q.z1 - q.z0) := by
  simp only [planeAt, Int.sub_mul, Int.mul_sub]
  omega

theorem stripeBracket {s : Int} {q : StripePair} {p : StripeBand}
    {c z l r : Int} {zb : Band}
    (hs : 0 < s) (hq : p.contains s q) (hz : zb.contains s z)
    (ord : q.z0 < q.z1) (align : q.aligned c z)
    (left : 0 < (planeBand p zb ⟨l,l⟩).lo)
    (right : (planeBand p zb ⟨r,r⟩).hi < 0) :
    (Band.mk l r).contains s c := by
  have hp := Int.mul_pos hs hs
  have a := signPositive
    (planeEnclosure (Int.le_of_lt hs) hq hz (scaledBand l s)) hp left
  have b := signNegative
    (planeEnclosure (Int.le_of_lt hs) hq hz (scaledBand r s)) hp right
  have hzpos : 0 ≤ q.z1 - q.z0 := by omega
  unfold StripePair.aligned at align
  rw [changeSlice q c z (l * s), align, Int.zero_add] at a
  rw [changeSlice q c z (r * s), align, Int.zero_add] at b
  constructor
  · change l * s ≤ c
    by_cases good : l * s ≤ c
    · exact good
    · have comp : c - l * s ≤ 0 := by omega
      have incompatible := Int.mul_le_mul_of_nonneg_right comp hzpos
      rw [Int.zero_mul] at incompatible
      omega
  · change c ≤ r * s
    by_cases good : c ≤ r * s
    · exact good
    · have comp : 0 ≤ c - r * s := by omega
      have incompatible := Int.mul_le_mul_of_nonneg_right comp hzpos
      rw [Int.zero_mul] at incompatible
      omega

theorem heightEnclosure {s : Int} {r : RodPair} {b : RodBand}
    {e : Point} {p : EyeBand} {z : Int} {zb : Band}
    (hs : 0 ≤ s) (hr : b.contains s r) (he : p.contains s e)
    (hz : zb.contains s z) :
    (heightBand b p zb).contains (s * s) (heightEdge r e z) :=
  bandAdd
    (bandMul hs hs (bandSub hr.2.2.2.1 hz) (bandSub hr.2.2.1 he.2.1))
    (bandMul hs hs (bandSub hr.2.2.2.1 he.2.2)
      (bandSub hr.2.2.2.2.2.2.1 hr.2.2.1))

theorem lateralEnclosure {s : Int} {r : RodPair} {b : RodBand}
    {e : Point} {p : EyeBand} {x : Int} {xb : Band}
    (hs : 0 ≤ s) (hr : b.contains s r) (he : p.contains s e)
    (hx : xb.contains s x) :
    (lateralBand b p xb).contains ((s * s) * s) (lateralEdge r e x) := by
  have left := bandAdd
    (bandMul hs hs (bandSub he.1 hx) (bandSub hr.2.2.2.2.2.2.1 hr.2.2.1))
    (bandMul hs hs (bandSub hr.2.2.2.2.1 hx) (bandSub hr.2.2.1 he.2.1))
  have rise := bandSub hr.2.2.2.2.2.2.2.2 hr.2.2.2.2.2.2.2.1
  have right := bandMul hs (Int.mul_nonneg hs hs)
    (bandSub hr.2.2.2.2.2.1 hr.2.2.2.2.1)
    (heightEnclosure hs hr he hr.2.2.2.2.2.2.2.1)
  rw [Int.mul_comm s (s * s)] at right
  exact bandAdd (bandMul (Int.mul_nonneg hs hs) hs left rise) right

theorem orderedOfBands {s : Int} {r : RodPair} {b : RodBand}
    {p : EyeBand} {e : Point}
    (hs : 0 < s) (hr : b.contains s r) (he : p.contains s e)
    (d1 : p.y.hi < b.nearY.lo) (d2 : b.nearY.hi < b.farY.lo)
    (x : b.nearL.hi < b.nearR.lo) (z : b.farZ0.hi < b.farZ1.lo) :
    r.ordered e := by
  exact ⟨
    Int.lt_of_le_of_lt he.2.1.2
      (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right d1 hs) hr.2.2.1.1),
    Int.lt_of_le_of_lt hr.2.2.1.2
      (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right d2 hs) hr.2.2.2.2.2.2.1.1),
    Int.lt_of_le_of_lt hr.1.2
      (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right x hs) hr.2.1.1),
    Int.lt_of_le_of_lt hr.2.2.2.2.2.2.2.1.2
      (Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right z hs) hr.2.2.2.2.2.2.2.2.1)⟩

theorem crossingOfBands {s : Int} {r : RodPair} {b : RodBand}
    {p : EyeBand} {e : Point}
    (hs : 0 < s) (hr : b.contains s r) (he : p.contains s e) (ord : r.ordered e)
    (z1 : 0 < (heightBand b p b.farZ0).lo)
    (z2 : (heightBand b p b.farZ1).hi < 0)
    (x1 : 0 < (lateralBand b p b.nearL).lo)
    (x2 : (lateralBand b p b.nearR).hi < 0) :
    r.crosses e := by
  have hp := Int.mul_pos hs hs
  have hq := Int.mul_pos hp hs
  have h0 := heightEnclosure (Int.le_of_lt hs) hr he hr.2.2.2.2.2.2.2.1
  have h1 := heightEnclosure (Int.le_of_lt hs) hr he hr.2.2.2.2.2.2.2.2
  have x0 := lateralEnclosure (Int.le_of_lt hs) hr he hr.1
  have x3 := lateralEnclosure (Int.le_of_lt hs) hr he hr.2.1
  exact ⟨ord, signPositive h0 hp z1, signNegative h1 hp z2,
    signPositive x0 hq x1, signNegative x3 hq x2⟩

theorem rejectLeft {s : Int} {r : RodPair} {b : RodBand} {p : EyeBand} {e : Point}
    (hs : 0 < s) (hr : b.contains s r) (he : p.contains s e)
    (sign : (lateralBand b p b.nearL).hi < 0) :
    lateralEdge r e r.nearL < 0 :=
  signNegative (lateralEnclosure (Int.le_of_lt hs) hr he hr.1)
    (Int.mul_pos (Int.mul_pos hs hs) hs) sign

theorem rejectBelow {s : Int} {r : RodPair} {b : RodBand} {p : EyeBand} {e : Point}
    (hs : 0 < s) (hr : b.contains s r) (he : p.contains s e)
    (sign : (heightBand b p b.farZ0).hi < 0) :
    heightEdge r e r.farZ0 < 0 :=
  signNegative (heightEnclosure (Int.le_of_lt hs) hr he hr.2.2.2.2.2.2.2.1)
    (Int.mul_pos hs hs) sign

theorem interiorWitness {r : RodPair} {e : Point} (h : r.crosses e) :
    InteriorWitness r e := by
  rcases h with ⟨_, a, b, c, d⟩
  refine ⟨_, _, _, _, a, ?_, c, ?_, rfl, rfl, rfl, rfl, ?_, ?_⟩ <;> omega

theorem positiveDenominators {r : RodPair} {e : Point} (h : r.ordered e) :
    0 < (r.nearY - e.y) * (r.farZ1 - r.farZ0) ∧
    0 < (r.farY - e.y) * (r.farZ1 - r.farZ0) ∧
    0 < r.nearR - r.nearL := by
  rcases h with ⟨a,b,c,d⟩
  exact ⟨Int.mul_pos (by omega) (by omega), Int.mul_pos (by omega) (by omega), by omega⟩

end Sightbank
