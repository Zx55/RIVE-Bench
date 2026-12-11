import Spec

namespace PondGrating

theorem sqMul (a b : Int) : sq (a*b) = sq a * sq b := by
  simp [sq, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]

theorem sqNonneg (a : Int) : 0 ≤ sq a := by
  by_cases nonneg : 0 ≤ a
  · exact Int.mul_nonneg nonneg nonneg
  · have neg : 0 ≤ -a := by omega
    simpa [sq, Int.neg_mul, Int.mul_neg] using Int.mul_nonneg neg neg

theorem mulMono {a b c d : Int} (ha : 0 ≤ a) (hc : 0 ≤ c) (ab : a ≤ b) (cd : c ≤ d) :
    a*c ≤ b*d := by
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ab hc)
    (Int.mul_le_mul_of_nonneg_left cd (Int.le_trans ha ab))

theorem sqMono {a b : Int} (ha : 0 ≤ a) (hab : a ≤ b) : sq a ≤ sq b :=
  mulMono ha ha hab hab

theorem sqStrict {a b : Int} (ha : 0 ≤ a) (hab : a < b) : sq a < sq b := by
  have first := Int.mul_le_mul_of_nonneg_right (Int.le_of_lt hab) ha
  have second := Int.mul_lt_mul_of_pos_left hab (show 0 < b by omega)
  exact Int.lt_of_le_of_lt first second

theorem squareBand {b : SpatialProofs.Interval} {s x : Int} (hs : 0 < s)
    (hlo : 0 ≤ b.lo) (h : BandAt b s x) :
    sq s * sq b.lo ≤ sq x ∧ sq x ≤ sq s * sq b.hi := by
  have low := Int.mul_nonneg (Int.le_of_lt hs) hlo
  rw [← sqMul, ← sqMul]
  exact ⟨sqMono low h.1, sqMono (Int.le_trans low h.1) h.2⟩

theorem liftProduct {s a b c d : Int} (h : a*b ≤ c*d) :
    (s*a)*(s*b) ≤ (s*c)*(s*d) := by
  have lift := Int.mul_le_mul_of_nonneg_left h (sqNonneg s)
  simpa [sq, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using lift

theorem opticalSlope (o : Observation) (s : Int) (w : World) (hs : 0 < s)
    (seen : Seen o s w) (cert : OpticalCertificate o) : BandAt o.slope s w.slope := by
  rcases cert with ⟨c0, n0, a0, t0, t1, low, high⟩
  obtain ⟨cl, ch⟩ := squareBand hs c0 seen.cosine
  obtain ⟨nl, nh⟩ := squareBand hs n0 seen.index
  rcases seen.physical with ⟨tpos, relation, _⟩
  rw [sqMul] at relation
  let A := sq w.cosine + sq w.index - sq s * sq unit
  let B := sq s * sq unit - sq w.cosine
  change A * sq w.slope = B * (sq s * sq unit) at relation

  have ba : sq s * (sq o.cosine.lo + sq o.index.lo - sq unit) ≤ A := by
    simp only [Int.mul_sub, Int.mul_add, A]
    omega
  have aa : A ≤ sq s * (sq o.cosine.hi + sq o.index.hi - sq unit) := by
    simp only [Int.mul_sub, Int.mul_add, A]
    omega
  have bb : sq s * (sq unit - sq o.cosine.hi) ≤ B := by
    simp only [Int.mul_sub, B]
    omega
  have ab : B ≤ sq s * (sq unit - sq o.cosine.lo) := by
    simp only [Int.mul_sub, B]
    omega
  have apos : 0 < A := Int.lt_of_lt_of_le (Int.mul_pos (Int.mul_pos hs hs) a0) ba
  have ulo : 0 ≤ s * o.slope.lo := Int.mul_nonneg (Int.le_of_lt hs) t0
  have uhi : 0 ≤ s * o.slope.hi := Int.mul_nonneg (Int.le_of_lt hs) t1
  have uu : 0 ≤ sq s * sq unit := Int.mul_nonneg (sqNonneg _) (sqNonneg _)

  have lower : A * sq (s * o.slope.lo) ≤ A * sq w.slope := by
    rw [relation, sqMul]
    exact Int.le_trans (Int.mul_le_mul_of_nonneg_right aa
      (Int.mul_nonneg (sqNonneg _) (sqNonneg _)))
      (Int.le_trans (liftProduct (s := sq s) low) (Int.mul_le_mul_of_nonneg_right bb uu))
  have upper : A * sq w.slope ≤ A * sq (s * o.slope.hi) := by
    rw [relation, sqMul]
    exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ab uu)
      (Int.le_trans (liftProduct (s := sq s) high) (Int.mul_le_mul_of_nonneg_right ba
        (Int.mul_nonneg (sqNonneg _) (sqNonneg _))))
  constructor
  · apply Int.le_of_not_gt
    intro outside
    have bad := Int.mul_lt_mul_of_pos_left (sqStrict tpos outside) apos
    omega
  · apply Int.le_of_not_gt
    intro outside
    have bad := Int.mul_lt_mul_of_pos_left (sqStrict uhi outside) apos
    omega

theorem liftAffine {s a b c d u : Int} (h : a * u ≤ b * u + c * d) :
    (s*a)*(s*u) ≤ (s*b)*(s*u) + (s*c)*(s*d) := by
  have lift := Int.mul_le_mul_of_nonneg_left h (sqNonneg s)
  simpa [sq, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using lift

theorem liftAffineUpper {s a b c d u : Int} (h : b * u + c * d ≤ a * u) :
    (s*b)*(s*u) + (s*c)*(s*d) ≤ (s*a)*(s*u) := by
  have lift := Int.mul_le_mul_of_nonneg_left h (sqNonneg s)
  simpa [sq, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using lift

theorem floorBand (o : Observation) (s : Int) (w : World) (hs : 0 < s)
    (seen : Seen o s w) (slope : BandAt o.slope s w.slope)
    (cert : PropagationCertificate o) : BandAt o.floorX s w.floorX := by
  rcases cert with ⟨d0, t0, low, high⟩
  have upos : 0 < s * unit := Int.mul_pos hs (by decide)
  have depth0 := Int.mul_nonneg (Int.le_of_lt hs) d0
  have slope0 := Int.mul_nonneg (Int.le_of_lt hs) t0
  obtain ⟨el, eh⟩ := seen.entry
  obtain ⟨dl, dh⟩ := seen.depth
  obtain ⟨tl, th⟩ := slope
  have ep := seen.physical.2.2
  have ll : (s * o.floorX.lo) * (s * unit) ≤ w.floorX * (s * unit) := by
    rw [ep]
    exact Int.le_trans (liftAffine low) (Int.add_le_add
      (Int.mul_le_mul_of_nonneg_right el (Int.le_of_lt upos)) (mulMono depth0 slope0 dl tl))
  have hh : w.floorX * (s * unit) ≤ (s * o.floorX.hi) * (s * unit) := by
    rw [ep]
    exact Int.le_trans (Int.add_le_add (Int.mul_le_mul_of_nonneg_right eh (Int.le_of_lt upos))
      (mulMono (Int.le_trans depth0 dl) (Int.le_trans slope0 tl) dh th)) (liftAffineUpper high)
  constructor
  · apply Int.le_of_not_gt
    intro outside
    have bad := Int.mul_lt_mul_of_pos_right outside upos
    omega
  · apply Int.le_of_not_gt
    intro outside
    have bad := Int.mul_lt_mul_of_pos_right outside upos
    omega

theorem inside (o : Observation) (s : Int) (w : World) (j : Fin 4) (hs : 0 < s)
    (seen : Seen o s w) (x : BandAt o.floorX s w.floorX) (cert : InsideCertificate o j) :
    Above w j := by
  obtain ⟨l, r, n, f⟩ := seen.park j
  obtain ⟨sl, sh⟩ := seen.slide
  obtain ⟨xl, xh⟩ := x
  obtain ⟨yl, yh⟩ := seen.cross
  obtain ⟨cl, cr, cn, cf⟩ := cert
  have left := Int.mul_lt_mul_of_pos_left cl hs
  have right := Int.mul_lt_mul_of_pos_left cr hs
  have near := Int.mul_lt_mul_of_pos_left cn hs
  have far := Int.mul_lt_mul_of_pos_left cf hs
  rw [Int.mul_add] at left right
  have l' := l.2
  have r' := r.1
  have n' := n.2
  have f' := f.1
  exact ⟨by omega, by omega, by omega, by omega⟩

theorem outside (o : Observation) (s : Int) (w : World) (j : Fin 4) (hs : 0 < s)
    (seen : Seen o s w) (x : BandAt o.floorX s w.floorX) (cert : SeparateCertificate o j) :
    ¬ Above w j := by
  obtain ⟨l, r, n, f⟩ := seen.park j
  obtain ⟨sl, sh⟩ := seen.slide
  obtain ⟨xl, xh⟩ := x
  obtain ⟨yl, yh⟩ := seen.cross
  rintro ⟨aboveL, aboveR, aboveN, aboveF⟩
  rcases cert with cl | cr | cn | cf
  · have margin := Int.mul_lt_mul_of_pos_left cl hs
    rw [Int.mul_add] at margin
    have bound := l.1
    omega
  · have margin := Int.mul_lt_mul_of_pos_left cr hs
    rw [Int.mul_add] at margin
    have bound := r.2
    omega
  · have margin := Int.mul_lt_mul_of_pos_left cn hs
    have bound := n.1
    omega
  · have margin := Int.mul_lt_mul_of_pos_left cf hs
    have bound := f.2
    omega

end PondGrating
