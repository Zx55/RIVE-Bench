import Spec

namespace AllotmentBisection

open SpatialProofs

private theorem plusV {a b : Interval} {x y : Int} (hx : a.Contains x) (hy : b.Contains y) :
    (plus a b).Contains (x+y) := by
  obtain ⟨a0,a1⟩ := hx
  obtain ⟨b0,b1⟩ := hy
  unfold plus Interval.Contains
  simp only
  omega

private theorem minusV {a b : Interval} {x y : Int} (hx : a.Contains x) (hy : b.Contains y) :
    (minus a b).Contains (x-y) := by
  obtain ⟨a0,a1⟩ := hx
  obtain ⟨b0,b1⟩ := hy
  unfold minus Interval.Contains
  simp only
  omega

private theorem fixedV (v : Int) : (const v).Contains v := by
  unfold const Interval.Contains
  simp

private theorem productLine {b : Interval} {y : Int} (hy : b.Contains y) (m : Int) :
    min (m*b.lo) (m*b.hi) ≤ m*y ∧ m*y ≤ max (m*b.lo) (m*b.hi) := by
  by_cases nonneg : 0 ≤ m
  · have lower := Int.mul_le_mul_of_nonneg_left hy.1 nonneg
    have upper := Int.mul_le_mul_of_nonneg_left hy.2 nonneg
    omega
  · have neg : m ≤ 0 := by omega
    have lower := Int.mul_le_mul_of_nonpos_left neg hy.2
    have upper := Int.mul_le_mul_of_nonpos_left neg hy.1
    omega

private theorem timesV {a b : Interval} {x y : Int} (hx : a.Contains x) (hy : b.Contains y) :
    (times a b).Contains (x*y) := by
  have ⟨alo, ahi⟩ := productLine hy a.lo
  have ⟨blo, bhi⟩ := productLine hy a.hi
  unfold times Interval.Contains
  simp only
  by_cases nonneg : 0 ≤ y
  · have lower := Int.mul_le_mul_of_nonneg_right hx.1 nonneg
    have upper := Int.mul_le_mul_of_nonneg_right hx.2 nonneg
    omega
  · have neg : y ≤ 0 := by omega
    have lower := Int.mul_le_mul_of_nonpos_right hx.2 neg
    have upper := Int.mul_le_mul_of_nonpos_right hx.1 neg
    omega

private theorem absV {x : Int} {b : Interval} (h : b.Contains x) :
    (absBounds b).Contains (absI x) := by
  obtain ⟨lo,hi⟩ := h
  unfold absBounds absI Interval.Contains
  simp only
  omega

private theorem denomV {e : Observation} {w : World} (n : PointSeen e.near w.near)
    (f : PointSeen e.far w.far) : (DI e).Contains (D w) := minusV f.2 n.2

private theorem lineV {e : Observation} {w : World} {p : Interval} {y : Int}
    (n : PointSeen e.near w.near) (f : PointSeen e.far w.far) (h : p.Contains y) :
    (lineI e p).Contains (line w y) :=
  plusV (timesV (minusV f.2 h) n.1) (timesV (minusV h n.2) f.1)

private theorem areaV {e : Rect Interval} {r : Rect Int} (h : RectSeen e r) :
    (areaI e).Contains (area r) :=
  timesV (minusV h.2.2.2 h.2.2.1) (minusV h.2.1 h.1)

private theorem signedV {e : Observation} {w : World} {rb : Rect Interval} {r : Rect Int}
    (n : PointSeen e.near w.near) (f : PointSeen e.far w.far)
    (h : RectSeen rb r) (safe : Safe e rb) :
    (signedBounds e rb).Contains (signed w r) := by
  have first := lineV n f h.2.2.1
  have last := lineV n f h.2.2.2
  have west := timesV (denomV n f) h.1
  by_cases left : Left e rb
  · have raw : leftOf w r := by
      unfold leftOf
      have a := left.1
      have b := left.2
      have c := first.2
      have d := last.2
      have g := west.1
      omega
    unfold signedBounds signed
    rw [if_pos left, if_pos raw]
    have result := minusV (fixedV 0) (timesV (denomV n f) (areaV h))
    simpa only [Int.zero_sub] using result
  · have inside : Interior e rb := Or.resolve_left safe left
    have raw : ¬ leftOf w r := by
      unfold leftOf
      have a := inside.1
      have b := west.2
      have c := first.1
      omega
    unfold signedBounds signed
    rw [if_neg left, if_neg raw]
    exact timesV (minusV h.2.2.2 h.2.2.1)
      (minusV (plusV first last) (timesV (denomV n f) (plusV h.1 h.2.1)))

theorem metricsV {e : Observation} {w : World} {k : Choice}
    (seen : Admits e w) (safe : BedSafe e k) :
    (scoreBounds e k).Contains (score w k) ∧ (fullAreaBounds e k).Contains (fullArea w k) := by
  have ⟨outer, notch, key⟩ := seen.2.2 k
  have out := signedV seen.1 seen.2.1 outer safe.1
  unfold scoreBounds score fullAreaBounds fullArea
  simp only
  by_cases has : (e.bed k).hasNotch = true
  · have hasW : (w.bed k).hasNotch = true := key.symm.trans has
    simp only [has, hasW, if_true]
    exact ⟨absV (minusV out (signedV seen.1 seen.2.1 notch (safe.2 has))),
           minusV (areaV outer) (areaV notch)⟩
  · have noW : ¬ (w.bed k).hasNotch = true := fun h => has (key.trans h)
    simp only [has, noW, if_false]
    exact ⟨absV (minusV out (fixedV 0)), minusV (areaV outer) (fixedV 0)⟩

private theorem productPositive {a b x y : Int}
    (ah : a ≤ x) (bh : b ≤ y) (a0 : 0 ≤ a) (b0 : 0 ≤ b) :
    a*b ≤ x*y :=
  Int.le_trans (Int.mul_le_mul_of_nonneg_left bh a0)
    (Int.mul_le_mul_of_nonneg_right ah (Int.le_trans b0 bh))

theorem preferFromBounds {e : Observation} {w : World} {a b : Choice}
    (seen : Admits e w) (sa : BedSafe e a) (sb : BedSafe e b) (gap : Separated e a b) :
    moreEven w a b := by
  have ⟨na, aa⟩ := metricsV seen sa
  have ⟨nb, ab⟩ := metricsV seen sb
  have lo := productPositive nb.1 aa.1 gap.2.1 (Int.le_of_lt gap.2.2.1)
  have hi := productPositive na.2 ab.2
    (Int.le_trans gap.1 na.1) (Int.le_trans (Int.le_of_lt gap.2.2.2.1) ab.1)
  have diff := gap.2.2.2.2
  unfold moreEven
  omega

end AllotmentBisection
