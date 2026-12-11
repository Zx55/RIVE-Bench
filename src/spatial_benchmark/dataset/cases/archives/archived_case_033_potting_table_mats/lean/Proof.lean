import Spec

namespace PottingTableMats

open SpatialProofs

private theorem sqMono {a b : Int} (aNonnegative : 0 ≤ a) (h : a ≤ b) : sq a ≤ sq b := by
  have bNonnegative := Int.le_trans aNonnegative h
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_left h aNonnegative)
    (Int.mul_le_mul_of_nonneg_right h bNonnegative)

private theorem sqAbs {x : Int} : sq (-x) = sq x := by simp [sq, Int.neg_mul, Int.mul_neg]

private theorem sqUpper {x b : Int} (low : -b ≤ x) (high : x ≤ b) : sq x ≤ sq b := by
  by_cases sign : 0 ≤ x
  · exact sqMono sign high
  · have pos : 0 ≤ -x := by omega
    have h : -x ≤ b := by omega
    simpa only [sqAbs] using sqMono pos h

private theorem upper {x c : Int} {xb cb : Interval} (px : xb.Contains x)
    (pc : cb.Contains c) : sq (x - c) ≤ sq (far xb cb) := by
  have low := Int.le_max_left (cb.hi - xb.lo) (xb.hi - cb.lo)
  have high := Int.le_max_right (cb.hi - xb.lo) (xb.hi - cb.lo)
  have hl := px.1
  have hh := px.2
  have cl := pc.1
  have ch := pc.2
  apply sqUpper
  · unfold far
    omega
  · unfold far
    omega

private theorem lower {x c : Int} {xb cb : Interval} (px : xb.Contains x)
    (pc : cb.Contains c) : sq (near xb cb) ≤ sq (x - c) := by
  have hl := px.1
  have hh := px.2
  have cl := pc.1
  have ch := pc.2
  unfold near
  by_cases sign : 0 ≤ x - c
  · apply sqMono
    · omega
    · omega
  · have nonneg : 0 ≤ -(x - c) := by omega
    have distance : max 0 (max (xb.lo - cb.hi) (cb.lo - xb.hi)) ≤ -(x - c) := by omega
    have h : sq (max 0 (max (xb.lo - cb.hi) (cb.lo - xb.hi))) ≤ sq (-(x - c)) := by
      apply sqMono
      · omega
      · exact distance
    simpa only [sqAbs] using h

private theorem spanFromEdges {a b : Interval} {l r x : Int}
    (lo : a.Contains l) (hi : b.Contains r) (p : l ≤ x) (q : x ≤ r) :
    (across a b).Contains x := by
  have first := lo.1
  have last := hi.2
  unfold across Interval.Contains
  simp only
  omega

private theorem spanLeft {a b : Interval} {x : Int} (h : a.Contains x) :
    (across a b).Contains x := by
  obtain ⟨low, high⟩ := h
  unfold across Interval.Contains
  simp only
  omega

private theorem spanRight {a b : Interval} {x : Int} (h : b.Contains x) :
    (across a b).Contains x := by
  obtain ⟨low, high⟩ := h
  unfold across Interval.Contains
  simp only
  omega

private theorem guardedPoint {m : Mat Int} {mb : Mat Interval} {tb : Tray Interval} {x y : Int}
    (seen : MatSeen mb m) (h : FitsBand mb tb)
    (px : (across tb.left tb.right).Contains x) (py : (across tb.bottom tb.top).Contains y) :
    Inside m x y := by
  have u := upper px seen.1
  have v := upper py seen.2.1
  have positive := h.1
  have radius := seen.2.2.1
  have rs := sqMono (by omega : 0 ≤ mb.radius.lo) radius
  have discriminant := h.2
  unfold Inside
  omega

theorem wholeRectFromBounds {o : Observation} {w : World} {k : Option} {x y : Int}
    (seen : Admits o w) (left : FitsBand o.leftMat (o.tray k)) (right : FitsBand o.rightMat (o.tray k))
    (xl : (w.tray k).left ≤ x) (xu : x ≤ (w.tray k).right)
    (yl : (w.tray k).bottom ≤ y) (yu : y ≤ (w.tray k).top) :
    Inside w.leftMat x y ∧ Inside w.rightMat x y := by
  obtain ⟨a, b, c, d⟩ := seen.2.2 k
  have px := spanFromEdges a b xl xu
  have py := spanFromEdges c d yl yu
  exact ⟨guardedPoint seen.1 left px py, guardedPoint seen.2.1 right px py⟩

theorem fitsFromBounds {o : Observation} {w : World} {k : Option} (seen : Admits o w)
    (left : FitsBand o.leftMat (o.tray k)) (right : FitsBand o.rightMat (o.tray k)) :
    Fits w k := by
  obtain ⟨xl, xr, yb, yt⟩ := seen.2.2 k
  have a := spanLeft (b := (o.tray k).right) xl
  have b := spanRight (a := (o.tray k).left) xr
  have c := spanLeft (b := (o.tray k).top) yb
  have d := spanRight (a := (o.tray k).bottom) yt
  exact ⟨⟨guardedPoint seen.1 left a c, guardedPoint seen.1 left b c,
           guardedPoint seen.1 left a d, guardedPoint seen.1 left b d⟩,
         ⟨guardedPoint seen.2.1 right a c, guardedPoint seen.2.1 right b c,
           guardedPoint seen.2.1 right a d, guardedPoint seen.2.1 right b d⟩⟩

private theorem missedPoint {m : Mat Int} {mb : Mat Interval} {t : Tray Int} {tb : Tray Interval}
    {ux uy : Bool} (seen : MatSeen mb m)
    (px : (xEdge tb ux).Contains (xEdge t ux)) (py : (yEdge tb uy).Contains (yEdge t uy))
    (h : MissesBand mb tb ux uy) : ¬ Inside m (xEdge t ux) (yEdge t uy) := by
  have a := lower px seen.1
  have b := lower py seen.2.1
  have radius := seen.2.2.2
  intro fit
  have rs := sqMono (by have f := fit.1; omega : 0 ≤ m.radius) radius
  have ok := fit.2
  have miss := h.2
  omega

private theorem rectangleHasCorner {m : Mat Int} {t : Tray Int} (f : RectFits m t) (ux uy : Bool) :
    Inside m (xEdge t ux) (yEdge t uy) := by
  cases ux <;> cases uy
  · exact f.1
  · exact f.2.2.1
  · exact f.2.1
  · exact f.2.2.2

private theorem edgeXSeen {o : Observation} {w : World} {k : Option}
    (seen : TraysSeen o w) (ux : Bool) : (xEdge (o.tray k) ux).Contains (xEdge (w.tray k) ux) := by
  cases ux
  · exact (seen k).1
  · exact (seen k).2.1

private theorem edgeYSeen {o : Observation} {w : World} {k : Option}
    (seen : TraysSeen o w) (uy : Bool) : (yEdge (o.tray k) uy).Contains (yEdge (w.tray k) uy) := by
  cases uy
  · exact (seen k).2.2.1
  · exact (seen k).2.2.2

theorem missLeftFromBounds {o : Observation} {w : World} {k : Option} (seen : Admits o w)
    (ux uy : Bool) (h : MissesBand o.leftMat (o.tray k) ux uy) : ¬ Fits w k := by
  intro fit
  exact (missedPoint seen.1 (edgeXSeen seen.2.2 ux) (edgeYSeen seen.2.2 uy) h)
    (rectangleHasCorner fit.1 ux uy)

theorem missRightFromBounds {o : Observation} {w : World} {k : Option} (seen : Admits o w)
    (ux uy : Bool) (h : MissesBand o.rightMat (o.tray k) ux uy) : ¬ Fits w k := by
  intro fit
  exact (missedPoint seen.2.1 (edgeXSeen seen.2.2 ux) (edgeYSeen seen.2.2 uy) h)
    (rectangleHasCorner fit.2 ux uy)

end PottingTableMats
