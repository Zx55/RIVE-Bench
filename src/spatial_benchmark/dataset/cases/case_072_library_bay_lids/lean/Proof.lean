import Spec

namespace LibraryLids

open SpatialProofs

private theorem cutAffine (f r y : Int) : cut f r y = f * 900 + (r - f) * y := by
  simp only [cut, Int.mul_sub, Int.sub_mul]
  omega

private theorem between {f r y : Int} {ys : Interval} (h : ys.Contains y) :
    min (cut f r ys.lo) (cut f r ys.hi) ≤ cut f r y ∧
    cut f r y ≤ max (cut f r ys.lo) (cut f r ys.hi) := by
  by_cases inc : 0 ≤ r - f
  · have lower := Int.mul_le_mul_of_nonneg_left h.1 inc
    have upper := Int.mul_le_mul_of_nonneg_left h.2 inc
    have lo := Int.min_le_left (cut f r ys.lo) (cut f r ys.hi)
    have hi := Int.le_max_right (cut f r ys.lo) (cut f r ys.hi)
    simp only [cutAffine] at lo hi ⊢
    omega
  · have dec : r - f ≤ 0 := by omega
    have lower := Int.mul_le_mul_of_nonpos_left dec h.2
    have upper := Int.mul_le_mul_of_nonpos_left dec h.1
    have lo := Int.min_le_right (cut f r ys.lo) (cut f r ys.hi)
    have hi := Int.le_max_left (cut f r ys.lo) (cut f r ys.hi)
    simp only [cutAffine] at lo hi ⊢
    omega

theorem cutFromBounds {o : Observation} {w : World} {y : Int} {ys : Interval}
    (seen : Admits o w) (hy : ys.Contains y) (lo : 0 ≤ y) (hi : y ≤ 900) :
    (cutBand o ys).Contains (cut w.front w.rear y) := by
  have nonneg : 0 ≤ 900 - y := by omega
  have lowFront := Int.mul_le_mul_of_nonneg_right seen.1.1 nonneg
  have lowRear := Int.mul_le_mul_of_nonneg_right seen.2.1.1 lo
  have highFront := Int.mul_le_mul_of_nonneg_right seen.1.2 nonneg
  have highRear := Int.mul_le_mul_of_nonneg_right seen.2.1.2 lo
  have low := (between (f := o.front.lo) (r := o.rear.lo) hy).1
  have high := (between (f := o.front.hi) (r := o.rear.hi) hy).2
  unfold Interval.Contains cutBand
  simp only
  unfold cut at low high ⊢
  omega

private theorem bothDepthBounds {o : Observation} {w : World} (seen : Admits o w) (k : Item) :
    (cutBand o (o.item k).near).Contains (cut w.front w.rear (w.item k).near) ∧
    (cutBand o (o.item k).far).Contains (cut w.front w.rear (w.item k).far) := by
  obtain ⟨_, _, hn, hf, near0, farMax, ord⟩ := seen.2.2 k
  exact ⟨cutFromBounds seen hn near0 (by omega), cutFromBounds seen hf (by omega) farMax⟩

theorem bridgesFromBounds {o : Observation} {w : World} {k : Item}
    (seen : Admits o w)
    (leftWitness : 900 * ((o.item k).left.hi + halfGap) < (cutBand o (o.item k).far).lo)
    (rightWitness : (cutBand o (o.item k).near).hi < 900 * ((o.item k).right.lo - halfGap)) :
    Bridges w k := by
  obtain ⟨cutNear, cutFar⟩ := bothDepthBounds seen k
  have leftX := (seen.2.2 k).1.2
  have rightX := (seen.2.2 k).2.1.1
  constructor
  · right
    unfold leftOfCut
    have h := cutFar.1
    omega
  · left
    unfold rightOfCut
    have h := cutNear.2
    omega

theorem entirelyLeft {o : Observation} {w : World} {k : Item} (seen : Admits o w)
    (near : 900 * (o.item k).right.hi < (cutBand o (o.item k).near).lo - 900 * halfGap)
    (far : 900 * (o.item k).right.hi < (cutBand o (o.item k).far).lo - 900 * halfGap) :
    ¬ Bridges w k := by
  obtain ⟨cutNear, cutFar⟩ := bothDepthBounds seen k
  have rightX := (seen.2.2 k).2.1.2
  have gapNonnegative : 0 ≤ halfGap := by decide
  intro active
  rcases active.2 with atNear | atFar
  · unfold rightOfCut at atNear
    have h := cutNear.1
    omega
  · unfold rightOfCut at atFar
    have h := cutFar.1
    omega

theorem entirelyRight {o : Observation} {w : World} {k : Item} (seen : Admits o w)
    (near : (cutBand o (o.item k).near).hi + 900 * halfGap < 900 * (o.item k).left.lo)
    (far : (cutBand o (o.item k).far).hi + 900 * halfGap < 900 * (o.item k).left.lo) :
    ¬ Bridges w k := by
  obtain ⟨cutNear, cutFar⟩ := bothDepthBounds seen k
  have leftX := (seen.2.2 k).1.1
  have gapNonnegative : 0 ≤ halfGap := by decide
  intro active
  rcases active.1 with atNear | atFar
  · unfold leftOfCut at atNear
    have h := cutNear.2
    omega
  · unfold leftOfCut at atFar
    have h := cutFar.2
    omega

end LibraryLids
