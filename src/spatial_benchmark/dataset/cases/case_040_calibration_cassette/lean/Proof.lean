import Spec

namespace CalibrationCassette

theorem differenceIn (a b : Band) (d x y : Int)
    (hx : a.contains d x) (hy : b.contains d y) :
    ({lo := a.lo - b.hi, hi := a.hi - b.lo} : Band).contains d (x-y) := by
  rcases hx with ⟨lx,hx⟩
  rcases hy with ⟨ly,hy⟩
  unfold Band.contains
  simp only [Int.sub_mul]
  omega

theorem mixingBound (a b : Band) (d x y s k : Int) (hs : 0 ≤ s) (hk : s ≤ k)
    (ha : a.contains d x) (hb : b.contains d y) :
    (mixing s k a.lo b.lo) * d ≤ mixing s k x y ∧
    mixing s k x y ≤ (mixing s k a.hi b.hi) * d := by
  rcases ha with ⟨la, ua⟩
  rcases hb with ⟨lb, ub⟩
  have nonneg : 0 ≤ k-s := by omega
  unfold mixing
  simp only [Int.add_mul, Int.mul_assoc]
  exact ⟨Int.add_le_add (Int.mul_le_mul_of_nonneg_left la nonneg) (Int.mul_le_mul_of_nonneg_left lb hs),
    Int.add_le_add (Int.mul_le_mul_of_nonneg_left ua nonneg) (Int.mul_le_mul_of_nonneg_left ub hs)⟩

theorem lowerLinear {q a b s k j n : Int} (hk : 0 ≤ k) (hn : 0 < n)
    (lh : j*k ≤ n*s) (rh : n*s ≤ (j+1)*k)
    (l : n*q ≤ mixing j n a b) (r : n*q ≤ mixing (j+1) n a b) :
    k*q ≤ mixing s k a b := by
  rcases Int.le_total a b with h | h
  · have w := Int.mul_le_mul_of_nonneg_right lh (show 0 ≤ b-a by omega)
    have v := Int.mul_le_mul_of_nonneg_right l hk
    unfold mixing at v ⊢
    simp only [Int.sub_mul, Int.add_mul, Int.mul_sub, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at w v ⊢
    -- Multiplying the desired inequality by the fixed positive subdivision count is order preserving.
    apply Int.le_of_mul_le_mul_left _ hn
    simp only [Int.mul_sub, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
    omega
  · have w := Int.mul_le_mul_of_nonneg_right rh (show 0 ≤ a-b by omega)
    have v := Int.mul_le_mul_of_nonneg_right r hk
    unfold mixing at v ⊢
    simp only [Int.sub_mul, Int.add_mul, Int.mul_sub, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at w v
    apply Int.le_of_mul_le_mul_left _ hn
    simp only [Int.sub_mul, Int.add_mul, Int.mul_sub, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
    omega


theorem chooseSection (s k : Int) (hk : 0 < k) (h0 : 0 ≤ s) (h1 : s ≤ k) :
    ∃ j : Fin 16, (Int.ofNat j.val)*k ≤ 16*s ∧ 16*s ≤ ((Int.ofNat j.val)+1)*k := by
  let q := (16*s) / k
  have q0 : 0 ≤ q := Int.ediv_nonneg (by omega) (by omega)
  have q16 : q ≤ 16 := (Int.ediv_le_iff_le_mul hk).2 (by omega)
  have lo : q*k ≤ 16*s := Int.ediv_mul_le _ (by omega)
  have hi : 16*s < (q+1)*k := (Int.ediv_lt_iff_lt_mul hk).1 (by omega)
  by_cases edge : q = 16
  · rw [edge] at lo
    refine ⟨15, ?_, ?_⟩
    · change 15*k ≤ 16*s
      omega
    · change 16*s ≤ 16*k
      omega
  · have conv : (Int.ofNat q.toNat) = q := Int.toNat_of_nonneg q0
    have range : q.toNat < 16 := by omega
    refine ⟨⟨q.toNat,range⟩, ?_, ?_⟩ <;> simp only [conv] <;> omega

theorem squareLower (g z : Int) (hg : 0 ≤ g) (h : g ≤ z ∨ g ≤ -z) :
    g*g ≤ z*z := by
  rcases h with h | h
  · exact Int.mul_self_le_mul_self hg h
  · simpa only [Int.neg_mul_neg] using Int.mul_self_le_mul_self hg h

theorem squareUpper (g z : Int) (_hg : 0 ≤ g) (low : -g ≤ z) (high : z ≤ g) :
    z*z ≤ g*g := by
  by_cases hz : 0 ≤ z
  · exact Int.mul_self_le_mul_self hz high
  · simpa only [Int.neg_mul_neg] using Int.mul_self_le_mul_self (show 0 ≤ -z by omega) (show -z ≤ g by omega)

theorem gapAxis (a b c : Band) (a' b' c' d s k j q : Int)
    (hd : 0 < d) (hk : 0 < k) (hs : 0 ≤ s) (hst : s ≤ k)
    (lo : j*k ≤ 16*s) (hi : 16*s ≤ (j+1)*k)
    (ha : a.contains d a') (hb : b.contains d b') (hc : c.contains d c')
    (cert : certGap a b c j q) :
    ((k*d)*q)*((k*d)*q) ≤ (mixing s k (a'-c') (b'-c')) * (mixing s k (a'-c') (b'-c')) := by
  obtain ⟨q0, v⟩ := cert
  apply squareLower
  · exact Int.mul_nonneg (Int.mul_nonneg (by omega) (by omega)) q0
  · rcases v with z | forward | backward
    · subst q
      simp only [Int.mul_zero]
      omega
    · rcases forward with ⟨left, right⟩
      have low := lowerLinear (q:=q) (n:=16) (by omega) (by omega) lo hi left right
      have h₁ := mixingBound _ _ _ _ _ _ _ hs hst (differenceIn a c d a' c' ha hc) (differenceIn b c d b' c' hb hc)
      left
      have h₂ := Int.mul_le_mul_of_nonneg_right low (show 0 ≤ d by omega)
      exact Int.le_trans (by simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, positionLower] using h₂) h₁.1
    · rcases backward with ⟨left, right⟩
      have low := lowerLinear (q:=q) (n:=16) (by omega) (by omega) lo hi left right
      have h₁ := mixingBound _ _ _ _ _ _ _ hs hst (differenceIn c a d c' a' hc ha) (differenceIn c b d c' b' hc hb)
      right
      have h₂ := Int.mul_le_mul_of_nonneg_right low (show 0 ≤ d by omega)
      have h₃ : (k*d)*q ≤ mixing s k (c'-a') (c'-b') :=
        Int.le_trans (by simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, positionLower] using h₂) h₁.1
      unfold mixing at h₃ ⊢
      simp only [Int.mul_sub] at h₃ ⊢
      omega

theorem capAxis (a b c : Band) (a' b' c' d s k q : Int)
    (hd : 0 < d) (hk : 0 < k) (hs : 0 ≤ s) (hst : s ≤ k)
    (ha : a.contains d a') (hb : b.contains d b') (hc : c.contains d c')
    (cert : certCap a b c s k q) :
    (mixing s k (a'-c') (b'-c'))*(mixing s k (a'-c') (b'-c')) ≤ ((k*d)*q)*((k*d)*q) := by
  rcases cert with ⟨q0, low, high⟩
  have h := mixingBound _ _ _ _ _ _ _ hs hst (differenceIn a c d a' c' ha hc) (differenceIn b c d b' c' hb hc)
  apply squareUpper
  · exact Int.mul_nonneg (Int.mul_nonneg (by omega) (by omega)) q0
  · have m := Int.mul_le_mul_of_nonneg_right low (show 0 ≤ d by omega)
    have chain := Int.le_trans m h.1
    simpa only [Int.neg_mul, Int.mul_neg, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, positionLower] using chain
  · have m := Int.mul_le_mul_of_nonneg_right high (show 0 ≤ d by omega)
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, positionUpper] using Int.le_trans h.2 m

theorem scaledNorm (p : Coord) (w : Int) :
    squaredNorm (fun i => w*p i) = squaredNorm p * (w*w) := by
  unfold squaredNorm
  simp only [Int.add_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]

theorem scaledStrict {a b w : Int} (h : a < b) (hw : 0 < w) :
    a*(w*w)<b*(w*w) :=
  Int.mul_lt_mul_of_pos_right h (Int.mul_pos hw hw)

theorem clearProof (line : PassageBands) (balls : Fin 6 → PointBands)
    (radius : Band) (gaps : Fin 6 → Fin 16 → Coord)
    (actual : Passage) (spheres : Fin 6 → Coord) (r d : Int)
    (hd : 0 < d) (r0 : 0 ≤ r)
    (hline : boxesContain line actual d)
    (hspheres : ∀ i, ballContains (balls i) (spheres i) d)
    (hrad : radius.contains d r)
    (cert : clearCertificate line balls radius gaps) :
    clears actual spheres r := by
  intro i s k hk hs hst
  obtain ⟨j,lo,hi⟩ := chooseSection s k hk hs hst
  have axis : ∀ t : Fin 3, ((k*d)*gaps i j t)*((k*d)*gaps i j t) ≤
      (delta actual (spheres i) s k t)*(delta actual (spheres i) s k t) :=
     fun t => gapAxis (line 0 t) (line 1 t) (balls i t) _ _ _ _ _ _ _ _
       hd hk hs hst lo hi (hline 0 t) (hline 1 t) (hspheres i t) ((cert i j).1 t)
  have nrm : squaredNorm (fun t => (k*d)*gaps i j t) ≤ squaredNorm (delta actual (spheres i) s k) :=
     Int.add_le_add (Int.add_le_add (axis 0) (axis 1)) (axis 2)
  rw [scaledNorm] at nrm
  have hscale := scaledStrict (cert i j).2 (Int.mul_pos hk hd)
  have hradScale := Int.mul_le_mul_of_nonneg_left hrad.2 (show 0 ≤ k by omega)
  have sq := Int.mul_self_le_mul_self (Int.mul_nonneg (show 0 ≤ k by omega) r0) hradScale
  have sq' : (k*r)*(k*r) ≤ (radius.hi*radius.hi)*((k*d)*(k*d)) := by
     simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using sq
  exact Int.lt_of_le_of_lt sq' (Int.lt_of_lt_of_le hscale nrm)

theorem hitProof (line : PassageBands) (ball : PointBands)
    (radius : Band) (caps : Coord)
    (actual : Passage) (sphere : Coord) (r d s k : Int)
    (hd : 0 < d) (hk : 0 < k) (hs : 0 ≤ s) (hst : s ≤ k)
    (hlo : 0 ≤ radius.lo)
    (hline : boxesContain line actual d)
    (hball : ballContains ball sphere d)
    (hrad : radius.contains d r)
    (cert : hitCertificate line ball radius s k caps) :
    ¬ safe actual sphere r := by
  intro safe'
  have axis : ∀ t : Fin 3,
     (delta actual sphere s k t)*(delta actual sphere s k t) ≤ ((k*d)*caps t)*((k*d)*caps t) :=
     fun t => capAxis (line 0 t) (line 1 t) (ball t) _ _ _ _ _ _ _
       hd hk hs hst (hline 0 t) (hline 1 t) (hball t) (cert.1 t)
  have nrm : squaredNorm (delta actual sphere s k) ≤ squaredNorm (fun t => (k*d)*caps t) :=
     Int.add_le_add (Int.add_le_add (axis 0) (axis 1)) (axis 2)
  rw [scaledNorm] at nrm
  have hscale := scaledStrict cert.2 (Int.mul_pos hk hd)
  have hradScale := Int.mul_le_mul_of_nonneg_left hrad.1 (show 0 ≤ k by omega)
  have nonneg := Int.mul_nonneg (show 0 ≤ k by omega) (Int.mul_nonneg hlo (show 0 ≤ d by omega))
  have sq := Int.mul_self_le_mul_self nonneg hradScale
  have sq' : (radius.lo*radius.lo)*((k*d)*(k*d)) ≤ (k*r)*(k*r) := by
     simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using sq
  have forced := Int.lt_of_le_of_lt nrm (Int.lt_of_lt_of_le hscale sq')
  have opposite := safe' s k hk hs hst
  omega

end CalibrationCassette
