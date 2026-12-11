import Spec

namespace PlanterDip

theorem positiveProduct {a b x y : Int} (ha : 0 ≤ a) (hb : 0 ≤ b)
    (ab : a ≤ x) (bb : b ≤ y) : a * b ≤ x * y := by
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right ab hb)
    (Int.mul_le_mul_of_nonneg_left bb (Int.le_trans ha ab))

theorem productHolds {a b : Band} {x y : Int} (hx : contains a x) (hy : contains b y)
    (ha : 0 ≤ a.lo) (hb : 0 ≤ b.lo) : contains (product a b) (x * y) := by
  exact ⟨positiveProduct ha hb hx.1 hy.1,
    positiveProduct (Int.le_trans ha hx.1) (Int.le_trans hb hy.1) hx.2 hy.2⟩

theorem readingBands {e : SourceBand} {r : Reading} (p : nonnegative e) (h : observed e r) :
    contains (volumeBand e) (displacement r) ∧ contains (faceBand e) (frontArea r) := by
  rcases p with ⟨l, d, w, f, g⟩
  rcases h with ⟨hl, hd, hw, hf, hg⟩
  have ld : 0 ≤ (product e.length e.depth).lo := Int.mul_nonneg l d
  exact ⟨productHolds (productHolds hl hd l d) hw ld w,
    productHolds hf hg (Int.le_of_lt f) (Int.le_of_lt g)⟩

theorem robustNearSound {v f a b : Band} {volume face x y : Int}
    (hv : contains v volume) (hf : contains f face) (hx : contains a x) (hy : contains b y)
    (ff : 0 ≤ f.lo) (ax : 0 ≤ a.lo) (byy : 0 ≤ b.lo) (cert : robustNear v f a b) :
    nearer volume face x y := by
  unfold nearer
  rcases cert with cert | cert
  · left
    constructor
    · have := cert.1
      have := hx.2
      have := hy.1
      omega
    · exact Int.lt_of_le_of_lt hv.2 (Int.lt_of_lt_of_le cert.2
        (positiveProduct ff (Int.add_nonneg ax byy) hf.1 (Int.add_le_add hx.1 hy.1)))
  · right
    constructor
    · have := cert.1
      have := hy.2
      have := hx.1
      omega
    · exact Int.lt_of_le_of_lt
        (positiveProduct (Int.le_trans ff hf.1) (Int.add_nonneg (Int.le_trans ax hx.1)
          (Int.le_trans byy hy.1)) hf.2 (Int.add_le_add hx.2 hy.2))
        (Int.lt_of_lt_of_le cert.2 hv.1)

theorem sourceDecision {e : SourceBand} {b : Fin 4 → Band} {r : Reading}
    {p : Fin 4 → Int} {i : Fin 4} (valid : nonnegative e) (h : observed e r)
    (hb : ∀ j, contains (b j) (p j)) (positive : ∀ j, 0 ≤ (b j).lo)
    (cert : ∀ j, i ≠ j → robustNear (volumeBand e) (faceBand e) (b i) (b j)) :
    closest r p i := by
  intro j hne
  have parea : 0 ≤ (faceBand e).lo := Int.mul_nonneg (Int.le_of_lt valid.2.2.2.1)
    (Int.le_of_lt valid.2.2.2.2)
  obtain ⟨volume, face⟩ := readingBands valid h
  exact robustNearSound volume face (hb i) (hb j) parea (positive i) (positive j) (cert j hne)

theorem nearerAsymmetric {volume face a b : Int}
    (h : nearer volume face a b) : ¬ nearer volume face b a := by
  unfold nearer at h ⊢
  rw [Int.add_comm b a]
  intro other
  rcases h with h | h <;> rcases other with x | x <;> omega

theorem rejectOther {r : Reading} {p : Fin 4 → Int} {i j : Fin 4}
    (h : closest r p i) (hne : i ≠ j) : ¬ closest r p j := by
  intro other
  exact nearerAsymmetric (h j hne) (other i hne.symm)

end PlanterDip
