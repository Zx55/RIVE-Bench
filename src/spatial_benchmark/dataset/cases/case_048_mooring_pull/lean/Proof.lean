import Spec

namespace Mooring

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

theorem scaledVector {b : VectorBand} {w : Vector} {u : Int}
    (hu : 0 ≤ u) (h : b.contains u w) (m : Int) :
    (b.scale m).contains u (w.scale m) := by
  have hm : (Band.mk m m).contains 1 m := by simp [Band.contains]
  constructor
  · simpa [VectorBand.scale, Vector.scale] using bandMul (by decide : (0 : Int) ≤ 1) hu hm h.1
  · simpa [VectorBand.scale, Vector.scale] using bandMul (by decide : (0 : Int) ≤ 1) hu hm h.2

theorem combinedVector {a b : VectorBand} {v w : Vector} {u : Int}
    (hv : a.contains u v) (hw : b.contains u w) :
    (a.add b).contains u (v.add w) :=
  ⟨bandAdd hv.1 hw.1, bandAdd hv.2 hw.2⟩

theorem resultFits {w : World} {b : Source} (h : w.satisfies b) :
    b.result.contains w.scale w.result := by
  unfold World.result Source.result
  rw [h.2.1, h.2.2.1]
  exact combinedVector
    (scaledVector (Int.le_of_lt h.1) h.2.2.2.1 b.redBlocks)
    (scaledVector (Int.le_of_lt h.1) h.2.2.2.2.1 b.tealBlocks)

theorem determinantFits {a b : VectorBand} {v w : Vector} {u : Int}
    (hu : 0 ≤ u) (hv : a.contains u v) (hw : b.contains u w) :
    (detBand a b).contains (u * u) (det v w) :=
  bandSub (bandMul hu hu hv.1 hw.2) (bandMul hu hu hv.2 hw.1)

theorem determinantPositive {a b : VectorBand} {v w : Vector} {u : Int}
    (hu : 0 < u) (hv : a.contains u v) (hw : b.contains u w)
    (hs : 0 < (detBand a b).lo) : 0 < det v w :=
  Int.lt_of_lt_of_le (Int.mul_pos hs (Int.mul_pos hu hu))
    (determinantFits (Int.le_of_lt hu) hv hw).1

theorem determinantNegative {a b : VectorBand} {v w : Vector} {u : Int}
    (hu : 0 < u) (hv : a.contains u v) (hw : b.contains u w)
    (hs : (detBand a b).hi < 0) : det v w < 0 :=
  Int.lt_of_le_of_lt (determinantFits (Int.le_of_lt hu) hv hw).2
    (Int.mul_neg_of_neg_of_pos hs (Int.mul_pos hu hu))

theorem allRealizable {w : World} {b : Source} (h : w.satisfies b)
    (p : 0 < b.redBlocks) (q : 0 < b.tealBlocks) (g : 0 < b.result.y.lo) :
    w.realizable :=
  ⟨h.1, h.2.1 ▸ p, h.2.2.1 ▸ q,
    Int.lt_of_lt_of_le (Int.mul_pos g h.1) (resultFits h).2.1⟩

def sectorOrdered (b : Source) (i : Fin 4) : Prop :=
  0 < (detBand (b.cleats i).leftRay (b.cleats i).rightRay).lo

instance (b : Source) (i : Fin 4) : Decidable (sectorOrdered b i) := by
  unfold sectorOrdered
  infer_instance

theorem orderedInAll {w : World} {b : Source} (h : w.satisfies b)
    (i : Fin 4) (p : sectorOrdered b i) :
    0 < det (w.cleats i).leftRay (w.cleats i).rightRay := by
  have m := h.2.2.2.2.2 i
  exact determinantPositive h.1 m.1 m.2 p

theorem acceptsFromBands {w : World} {b : Source} (h : w.satisfies b)
    (i : Fin 4) (o : sectorOrdered b i)
    (p : 0 < (detBand (b.cleats i).leftRay b.result).lo)
    (q : 0 < (detBand b.result (b.cleats i).rightRay).lo) :
    w.accepts i := by
  have m := h.2.2.2.2.2 i
  exact ⟨orderedInAll h i o, determinantPositive h.1 m.1 (resultFits h) p,
    determinantPositive h.1 (resultFits h) m.2 q⟩

theorem rejectLeft {w : World} {b : Source} (h : w.satisfies b) (i : Fin 4)
    (p : (detBand (b.cleats i).leftRay b.result).hi < 0) : ¬w.accepts i := by
  have l := determinantNegative h.1 (h.2.2.2.2.2 i).1 (resultFits h) p
  intro good
  exact (Int.not_lt.mpr (Int.le_of_lt l)) good.2.1

theorem rejectRight {w : World} {b : Source} (h : w.satisfies b) (i : Fin 4)
    (p : (detBand b.result (b.cleats i).rightRay).hi < 0) : ¬w.accepts i := by
  have r := determinantNegative h.1 (resultFits h) (h.2.2.2.2.2 i).2 p
  intro good
  exact (Int.not_lt.mpr (Int.le_of_lt r)) good.2.2

theorem originalNetZero (w : World) :
    (w.result.add w.hidden).x = 0 ∧ (w.result.add w.hidden).y = 0 := by
  simp [World.hidden, Vector.add, Vector.scale] <;> omega

private theorem positiveFactor {d p : Int} (hd : 0 < d) (h : 0 < d * p) :
    0 < p := by
  by_cases hp : 0 < p
  · exact hp
  · have bound := Int.mul_le_mul_of_nonneg_left
      (Int.le_of_not_gt hp) (Int.le_of_lt hd)
    simp only [Int.mul_zero] at bound
    omega

/-- In a strictly oriented sector, the determinant witnesses exactly characterize
    positive tension coefficients. -/
theorem positiveBalanceIff (u v r : Vector) (h : 0 < det u v) :
    PositiveBalance u v r ↔ 0 < det u r ∧ 0 < det r v := by
  constructor
  · rintro ⟨a,b,d,ha,hb,hd,hx,hy⟩
    have leftX := congrArg (fun z => z * v.y) hx
    have leftY := congrArg (fun z => z * v.x) hy
    have rightX := congrArg (fun z => z * u.y) hx
    have rightY := congrArg (fun z => z * u.x) hy
    have first : a * det u v = d * det r v := by
      unfold det
      simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul, Int.mul_comm,
        Int.mul_left_comm, Int.mul_assoc] at leftX leftY ⊢
      omega
    have second : b * det u v = d * det u r := by
      unfold det
      simp only [Int.mul_sub, Int.sub_mul, Int.mul_add, Int.add_mul, Int.mul_comm,
        Int.mul_left_comm, Int.mul_assoc] at rightX rightY ⊢
      omega
    exact ⟨positiveFactor hd (second ▸ Int.mul_pos hb h),
      positiveFactor hd (first ▸ Int.mul_pos ha h)⟩
  · rintro ⟨p,q⟩
    refine ⟨det r v, det u r, det u v, q, p, h, ?_, ?_⟩ <;>
      simp only [det, Int.mul_sub, Int.sub_mul, Int.mul_comm,
        Int.mul_left_comm, Int.mul_assoc] <;> omega

theorem optionMeansBalance (w : World) (i : Fin 4)
    (h : 0 < det (w.cleats i).leftRay (w.cleats i).rightRay) :
    w.accepts i ↔ PositiveBalance (w.cleats i).leftRay (w.cleats i).rightRay w.result := by
  unfold World.accepts
  rw [positiveBalanceIff _ _ _ h]
  exact ⟨fun a => a.2, fun a => ⟨h,a⟩⟩

end Mooring
