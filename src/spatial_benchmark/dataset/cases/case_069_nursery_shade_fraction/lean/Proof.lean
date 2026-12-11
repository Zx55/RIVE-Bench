import Spec

namespace Nursery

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

theorem bandScale {v s k : Int} {b : Band} (hs : 0≤s) (h : b.contains s v) :
    (b.scale k).contains s (k*v) := by
  unfold Band.scale
  have a : (Band.mk k k).contains 1 k := by simp [Band.contains]
  simpa only [Int.one_mul] using bandMul (by decide : (0:Int)≤1) hs a h

theorem bandMin {a b : Band} {s x y : Int} (hs : 0 ≤ s)
    (hx : a.contains s x) (hy : b.contains s y) :
    (a.least b).contains s (min x y) := by
  unfold Band.least Band.contains at *
  simp only [minOfScaled _ _ _ hs]
  omega

theorem bandMax {a b : Band} {s x y : Int} (hs : 0 ≤ s)
    (hx : a.contains s x) (hy : b.contains s y) :
    (a.most b).contains s (max x y) := by
  unfold Band.most Band.contains at *
  simp only [maxOfScaled _ _ _ hs]
  omega

theorem bandZero (s : Int) : (Band.mk 0 0).contains s 0 := by simp [Band.contains]

theorem bandPos {a : Band} {s x : Int} (hs : 0 ≤ s)
    (h : a.contains s x) : (rangeArith.pos a).contains s (exactArith.pos x) :=
  bandMax hs h (bandZero s)

theorem cutFits {s : Int} {p q : Rect Int} {P Q : Rect Band}
    (hs : 0 ≤ s) (hp : p.fits P s) (hq : q.fits Q s) :
    (exactArith.cut p q).fits (rangeArith.cut P Q) s := by
  have hx := bandMax hs hp.1 hq.1
  have hy := bandMax hs hp.2.1 hq.2.1
  exact ⟨hx, hy,
    bandMax hs hx (bandMin hs hp.2.2.1 hq.2.2.1),
    bandMax hs hy (bandMin hs hp.2.2.2 hq.2.2.2)⟩

theorem areaFits {s : Int} {p : Rect Int} {P : Rect Band}
    (hs : 0 ≤ s) (h : p.fits P s) :
    (rangeArith.area P).contains (s*s) (exactArith.area p) :=
  bandMul hs hs (bandPos hs (bandSub h.2.2.1 h.1))
    (bandPos hs (bandSub h.2.2.2 h.2.1))

theorem unionFits {s : Int} {p q : Rect Int} {P Q : Rect Band}
    (hs : 0 ≤ s) (hp : p.fits P s) (hq : q.fits Q s) :
    (rangeArith.union P Q).contains (s*s) (exactArith.union p q) := by
  have l := bandPos hs (bandSub (bandMin hs hq.2.2.1 hp.1) hq.1)
  have r := bandPos hs (bandSub hq.2.2.1 (bandMax hs hq.1 hp.2.2.1))
  have m := bandPos hs (bandSub (bandMin hs hq.2.2.1 hp.2.2.1) (bandMax hs hq.1 hp.1))
  have d := bandPos hs (bandSub (bandMin hs hq.2.2.2 hp.2.1) hq.2.1)
  have u := bandPos hs (bandSub hq.2.2.2 (bandMax hs hq.2.1 hp.2.2.2))
  have h := bandPos hs (bandSub hq.2.2.2 hq.2.1)
  exact bandAdd (bandAdd (areaFits hs hp) (bandMul hs hs (bandAdd l r) h))
    (bandMul hs hs m (bandAdd d u))

theorem projectFits {s k x y : Int} {K X Y : Band} {p : Rect Int} {P : Rect Band}
    (hs : 0 ≤ s) (hk : K.contains s k) (hx : X.contains (s*s) x)
    (hy : Y.contains (s*s) y) (hp : p.fits P s) :
    (exactArith.project k x y p).fits (rangeArith.project K X Y P) (s*s) :=
  ⟨bandAdd (bandMul hs hs hk hp.1) hx, bandAdd (bandMul hs hs hk hp.2.1) hy,
   bandAdd (bandMul hs hs hk hp.2.2.1) hx, bandAdd (bandMul hs hs hk hp.2.2.2) hy⟩

theorem signalFits {p : Site} {q : Shape Band} (h : p.fits q) (i : Fin 4) :
    (Source.guard q i).contains ((p.s*p.s)*(p.s*p.s))
      (exactArith.signal (1000*p.s) p.toShape i) := by
  rcases h with ⟨hpos, sx, sy, uh, lh, stop, upper, lower, beds, seat⟩
  have hs := Int.le_of_lt hpos
  have hss := Int.mul_nonneg hs hs
  have hk : (Band.mk 1000 1000).contains p.s (1000*p.s) := by simp [Band.contains]
  have hv := bandZero (p.s*p.s)
  have ht := projectFits hs hk hv hv (beds i)
  have hUpper := projectFits hs hk (bandMul hs hs uh sx) (bandMul hs hs uh sy) upper
  have step : (if q.second then (Band.mk 1000 1000).mul q.stop else ⟨0,0⟩).contains
      (p.s*p.s) (if p.second then (1000*p.s)*p.stop else 0) := by
    rw [seat]
    cases q.second <;> simp only [Bool.true_eq, Bool.false_eq_true, ↓reduceIte]
    · exact hv
    · exact bandMul hs hs hk stop
  have hLower := projectFits hs hk (bandAdd (bandMul hs hs lh sx) step) (bandMul hs hs lh sy) lower
  have shade := unionFits hss (cutFits hss ht hUpper) (cutFits hss ht hLower)
  exact bandSub (bandAdd shade shade) (areaFits hss ht)

theorem positiveProjectionDenominator (p : Site) (hs : 0 < p.s) : 0 < 1000*(p.s*p.s) :=
  Int.mul_pos (by decide) (Int.mul_pos hs hs)

theorem supported {p : Site} {q : Shape Band} {i : Fin 4}
    (h : p.fits q) (sure : 0 < (Source.guard q i).lo) : p.more i := by
  have s2 := Int.mul_pos h.1 h.1
  have h4 := Int.mul_pos s2 s2
  have guard := Int.mul_pos sure h4
  exact Int.lt_of_lt_of_le guard (signalFits h i).1

theorem excluded {p : Site} {q : Shape Band} {i : Fin 4}
    (h : p.fits q) (sure : (Source.guard q i).hi ≤ 0) : ¬ p.more i := by
  have s2 := Int.mul_pos h.1 h.1
  have h4 := Int.le_of_lt (Int.mul_pos s2 s2)
  have guard := Int.mul_nonpos_of_nonpos_of_nonneg sure h4
  intro more
  have nonpos := Int.le_trans (signalFits h i).2 guard
  unfold Site.more at more
  omega

theorem oneFromFits {p : Site} {q : Shape Band} (h : p.fits q) (i : Fin 4) :
    FitsOption p i (q.coordinates i) q.second := by
  rcases h with ⟨hp, sx, sy, uh, lh, stop, upper, lower, bed, seat⟩
  refine ⟨hp,seat,?_⟩
  intro k
  have atLeastOne : k = 0 ∨ k = 1 ∨ k = 2 ∨ k = 3 ∨ k = 4 ∨ k = 5 ∨ k = 6 ∨ k = 7 ∨ k = 8 ∨ k = 9 ∨ k = 10 ∨ k = 11 ∨ k = 12 ∨ k = 13 ∨ k = 14 ∨ k = 15 ∨ k = 16 := by omega
  rcases atLeastOne with hk | hk | hk | hk | hk | hk | hk | hk | hk | hk | hk | hk | hk | hk | hk | hk | hk <;> subst k
  · exact sx
  · exact sy
  · exact uh
  · exact lh
  · exact stop
  · exact upper.1
  · exact upper.2.1
  · exact upper.2.2.1
  · exact upper.2.2.2
  · exact lower.1
  · exact lower.2.1
  · exact lower.2.2.1
  · exact lower.2.2.2
  · exact (bed i).1
  · exact (bed i).2.1
  · exact (bed i).2.2.1
  · exact (bed i).2.2.2


theorem restoredFits {p : Site} {q : Coordinates Band} {i : Fin 4} {second : Bool}
    (h : FitsOption p i q second) : (p.restored i).fits (restoredShape q second) := by
  have h' := h.2.2
  exact ⟨h.1,h' 0,h' 1,h' 2,h' 3,h' 4,
    ⟨h' 5,h' 6,h' 7,h' 8⟩,
    ⟨h' 9,h' 10,h' 11,h' 12⟩,
    fun _ => ⟨h' 13,h' 14,h' 15,h' 16⟩,h.2.1⟩

theorem branch {p : Site} {q : Coordinates Band} {i : Fin 4} {second : Bool}
    (h : FitsOption p i q second) (k : Fin 17) (mid : Int) :
    FitsOption p i (alter q k ⟨(q k).lo,mid⟩) second ∨
    FitsOption p i (alter q k ⟨mid,(q k).hi⟩) second := by
  have original := h.2.2 k
  by_cases hh : p.toShape.coordinates i k ≤ mid * p.s
  · left
    refine ⟨h.1,h.2.1,?_⟩
    intro j
    by_cases eq : j = k
    · subst j
      simp [alter]
      exact ⟨original.1,hh⟩
    · simpa only [alter,if_neg eq] using h.2.2 j
  · right
    refine ⟨h.1,h.2.1,?_⟩
    intro j
    by_cases eq : j = k
    · subst j
      simp [alter]
      exact ⟨(show mid * p.s ≤ p.toShape.coordinates i k from by omega),original.2⟩
    · simpa only [alter,if_neg eq] using h.2.2 j

theorem unionBands {a b : Band} {s x : Int} (hs : 0 ≤ s)
    (h : a.contains s x ∨ b.contains s x) :
    (Band.mk (min a.lo b.lo) (max a.hi b.hi)).contains s x := by
  unfold Band.contains at *
  simp only [minOfScaled _ _ _ hs, maxOfScaled _ _ _ hs]
  omega

theorem certifiedBound {p : Site} {i : Fin 4} {second : Bool}
    (tree : Tree) (q : Coordinates Band) (h : FitsOption p i q second) :
    (tree.bound q second).contains ((p.s*p.s)*(p.s*p.s))
      (exactArith.signal (1000*p.s) p.toShape i) := by
  induction tree generalizing q with
  | leaf =>
    have result := signalFits (restoredFits h) 0
    exact result
  | split k mid l r hl hr =>
    apply unionBands
    · have sq := Int.mul_nonneg (Int.le_of_lt h.1) (Int.le_of_lt h.1)
      exact Int.mul_nonneg sq sq
    · rcases branch h k mid with less | more
      · exact Or.inl (hl _ less)
      · exact Or.inr (hr _ more)

theorem treeSupported {p : Site} {q : Shape Band} {i : Fin 4}
    (tree : Tree) (h : p.fits q)
    (sure : 0 < (tree.bound (q.coordinates i) q.second).lo) : p.more i := by
  have s2 := Int.mul_pos h.1 h.1
  have h4 := Int.mul_pos s2 s2
  have sign := Int.mul_pos sure h4
  exact Int.lt_of_lt_of_le sign (certifiedBound tree _ (oneFromFits h i)).1

theorem treeExcluded {p : Site} {q : Shape Band} {i : Fin 4}
    (tree : Tree) (h : p.fits q)
    (sure : (tree.bound (q.coordinates i) q.second).hi ≤ 0) : ¬ p.more i := by
  have s2 := Int.mul_pos h.1 h.1
  have h4 := Int.le_of_lt (Int.mul_pos s2 s2)
  have sign := Int.mul_nonpos_of_nonpos_of_nonneg sure h4
  intro more
  have nonpos := Int.le_trans (certifiedBound tree _ (oneFromFits h i)).2 sign
  unfold Site.more at more
  omega

end Nursery
