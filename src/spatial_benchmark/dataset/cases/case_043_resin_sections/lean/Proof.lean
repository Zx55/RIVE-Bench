import Spec

namespace ResinSections

set_option maxHeartbeats 2000000

def Band.sub (i j : Band) : Band := ⟨i.lo - j.hi, i.hi - j.lo⟩

theorem fitsSub {i j : Band} {s x y : Int} (xi : i.fit s x) (yj : j.fit s y) :
    (i.sub j).fit s (x - y) := by
  unfold Band.fit Band.sub at *
  simp only [Int.sub_mul]
  omega

def Band.mul (i j : Band) : Band :=
  let a := i.lo * j.lo
  let b := i.lo * j.hi
  let c := i.hi * j.lo
  let d := i.hi * j.hi
  ⟨min (min a b) (min c d), max (max a b) (max c d)⟩

theorem enclosedProduct {i j : Band} {x y dx dy : Int}
    (ax : i.fit dx x) (ay : j.fit dy y) (hx : 0 ≤ dx) (hy : 0 ≤ dy) :
    (i.mul j).fit (dx * dy) (x * y) := by
  unfold Band.fit at ax ay ⊢
  have dxy := Int.mul_nonneg hx hy
  have hlo₁ : (i.mul j).lo ≤ i.lo*j.lo := by
    unfold Band.mul
    exact Int.le_trans (Int.min_le_left _ _) (Int.min_le_left _ _)
  have hlo₂ : (i.mul j).lo ≤ i.lo*j.hi := by
    unfold Band.mul
    exact Int.le_trans (Int.min_le_left _ _) (Int.min_le_right _ _)
  have hlo₃ : (i.mul j).lo ≤ i.hi*j.lo := by
    unfold Band.mul
    exact Int.le_trans (Int.min_le_right _ _) (Int.min_le_left _ _)
  have hlo₄ : (i.mul j).lo ≤ i.hi*j.hi := by
    unfold Band.mul
    exact Int.le_trans (Int.min_le_right _ _) (Int.min_le_right _ _)
  have hhi₁ : i.lo*j.lo ≤ (i.mul j).hi := by
    unfold Band.mul
    exact Int.le_trans (Int.le_max_left _ _) (Int.le_max_left _ _)
  have hhi₂ : i.lo*j.hi ≤ (i.mul j).hi := by
    unfold Band.mul
    exact Int.le_trans (Int.le_max_right _ _) (Int.le_max_left _ _)
  have hhi₃ : i.hi*j.lo ≤ (i.mul j).hi := by
    unfold Band.mul
    exact Int.le_trans (Int.le_max_left _ _) (Int.le_max_right _ _)
  have hhi₄ : i.hi*j.hi ≤ (i.mul j).hi := by
    unfold Band.mul
    exact Int.le_trans (Int.le_max_right _ _) (Int.le_max_right _ _)
  have lo₁ : (i.mul j).lo*(dx*dy) ≤ (i.lo*dx)*(j.lo*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hlo₁ dxy
  have lo₂ : (i.mul j).lo*(dx*dy) ≤ (i.lo*dx)*(j.hi*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hlo₂ dxy
  have lo₃ : (i.mul j).lo*(dx*dy) ≤ (i.hi*dx)*(j.lo*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hlo₃ dxy
  have lo₄ : (i.mul j).lo*(dx*dy) ≤ (i.hi*dx)*(j.hi*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hlo₄ dxy
  have hi₁ : (i.lo*dx)*(j.lo*dy) ≤ (i.mul j).hi*(dx*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hhi₁ dxy
  have hi₂ : (i.lo*dx)*(j.hi*dy) ≤ (i.mul j).hi*(dx*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hhi₂ dxy
  have hi₃ : (i.hi*dx)*(j.lo*dy) ≤ (i.mul j).hi*(dx*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hhi₃ dxy
  have hi₄ : (i.hi*dx)*(j.hi*dy) ≤ (i.mul j).hi*(dx*dy) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right hhi₄ dxy
  by_cases sx : 0 ≤ x
  · constructor
    · have mid := Int.mul_le_mul_of_nonneg_left ay.1 sx
      by_cases sj : 0 ≤ j.lo * dy
      · exact Int.le_trans lo₁ (Int.le_trans (Int.mul_le_mul_of_nonneg_right ax.1 sj) mid)
      · exact Int.le_trans lo₃ (Int.le_trans (Int.mul_le_mul_of_nonpos_right ax.2 (by omega)) mid)
    · have mid := Int.mul_le_mul_of_nonneg_left ay.2 sx
      by_cases sj : 0 ≤ j.hi * dy
      · exact Int.le_trans mid (Int.le_trans (Int.mul_le_mul_of_nonneg_right ax.2 sj) hi₄)
      · exact Int.le_trans mid (Int.le_trans (Int.mul_le_mul_of_nonpos_right ax.1 (by omega)) hi₂)
  · have sx' : x ≤ 0 := by omega
    constructor
    · have mid := Int.mul_le_mul_of_nonpos_left sx' ay.2
      by_cases sj : 0 ≤ j.hi * dy
      · exact Int.le_trans lo₂ (Int.le_trans (Int.mul_le_mul_of_nonneg_right ax.1 sj) mid)
      · exact Int.le_trans lo₄ (Int.le_trans (Int.mul_le_mul_of_nonpos_right ax.2 (by omega)) mid)
    · have mid := Int.mul_le_mul_of_nonpos_left sx' ay.1
      by_cases sj : 0 ≤ j.lo * dy
      · exact Int.le_trans mid (Int.le_trans (Int.mul_le_mul_of_nonneg_right ax.2 sj) hi₃)
      · exact Int.le_trans mid (Int.le_trans (Int.mul_le_mul_of_nonpos_right ax.1 (by omega)) hi₁)

def subThree (i : Three Band) (j : Band) : Three Band :=
  ⟨i.a.sub j, i.b.sub j, i.c.sub j⟩

def cutMinus (j : Band) (i : Three Band) : Three Band :=
  ⟨j.sub i.a, j.sub i.b, j.sub i.c⟩

def dotBand (b c : Three Band) : Band :=
  let a := b.a.mul c.a
  let x := b.b.mul c.b
  let y := b.c.mul c.c
  ⟨a.lo + x.lo + y.lo, a.hi + x.hi + y.hi⟩

theorem lowerGap_form (w : World) (v : Vertex) :
    lowerGap w v = weighted ⟨w.cut - w.lower.a, w.cut - w.lower.b, w.cut - w.lower.c⟩ v.weights := by
  simp only [lowerGap, diffs, weighted, Int.sub_zero, Int.sub_mul]
  omega

theorem enclosedDot {b c : Three Band} {h : Three Int} {s : Int} {v : Vertex}
    (hfit : fitThree b s h) (vfit : fitsVertex c v) (ps : 0 < s) :
    (dotBand b c).fit (s * v.den) (PointScale * weighted h v.weights) := by
  rcases hfit with ⟨ha, hb, hc⟩
  rcases vfit with ⟨dv, _, ca, cb, cc⟩
  have na := enclosedProduct ha ca (Int.le_of_lt ps) (Int.le_of_lt dv)
  have nb := enclosedProduct hb cb (Int.le_of_lt ps) (Int.le_of_lt dv)
  have nc := enclosedProduct hc cc (Int.le_of_lt ps) (Int.le_of_lt dv)
  unfold Band.fit at na nb nc ⊢
  simp only [dotBand, weighted, Int.mul_add, Int.add_mul]
  have reorder (n k : Int) : n * (PointScale * k) = PointScale * (n * k) := by
    rw [← Int.mul_assoc, Int.mul_comm n PointScale, Int.mul_assoc]
  rw [reorder] at na nb nc
  omega

def lowerBand (e : Evidence) (i : Fin 4) (s t : Bool) : Band :=
  dotBand (cutMinus e.cut e.lower) ((e.panels i).get s t)

def upperBand (e : Evidence) (i : Fin 4) (s t : Bool) : Band :=
  dotBand (subThree e.upper e.cut) ((e.panels i).get s t)

theorem boundsLower {e : Evidence} {w : World} (h : Admits e w) (i : Fin 4) (s t : Bool) :
    (lowerBand e i s t).fit (w.hden * ((w.panels i).get s t).den)
      (PointScale * lowerGap w ((w.panels i).get s t)) := by
  rw [lowerGap_form]
  exact enclosedDot ⟨fitsSub h.2.2.2.1 h.2.1.1, fitsSub h.2.2.2.1 h.2.1.2.1,
    fitsSub h.2.2.2.1 h.2.1.2.2⟩ (h.2.2.2.2 i s t) h.1

theorem boundsUpper {e : Evidence} {w : World} (h : Admits e w) (i : Fin 4) (s t : Bool) :
    (upperBand e i s t).fit (w.hden * ((w.panels i).get s t).den)
      (PointScale * upperGap w ((w.panels i).get s t)) :=
  enclosedDot ⟨fitsSub h.2.2.1.1 h.2.2.2.1, fitsSub h.2.2.1.2.1 h.2.2.2.1,
    fitsSub h.2.2.1.2.2 h.2.2.2.1⟩ (h.2.2.2.2 i s t) h.1

theorem gapPositive {i : Band} {s d gap : Int} (hs : 0 < s) (hd : 0 < d)
    (separated : 0 < i.lo) (hfit : i.fit (s*d) (PointScale*gap)) : 0 < gap := by
  have hm := Int.mul_pos separated (Int.mul_pos hs hd)
  have scale := Int.lt_of_lt_of_le hm hfit.1
  by_cases h : 0 < gap
  · exact h
  · have nonpos := Int.mul_nonpos_of_nonneg_of_nonpos (by decide : 0 ≤ PointScale) (by omega : gap ≤ 0)
    omega

theorem gapNegative {i : Band} {s d gap : Int} (hs : 0 < s) (hd : 0 < d)
    (separated : i.hi < 0) (hfit : i.fit (s*d) (PointScale*gap)) : gap < 0 := by
  have hm := Int.mul_neg_of_neg_of_pos separated (Int.mul_pos hs hd)
  have scale := Int.lt_of_le_of_lt hfit.2 hm
  by_cases h : gap < 0
  · exact h
  · have nonneg := Int.mul_nonneg (by decide : 0 ≤ PointScale) (by omega : 0 ≤ gap)
    omega

theorem atEnd {w : World} {p q : Vertex} (endpt : Bool)
    (low : 0 ≤ lowerGap w (if endpt then q else p))
    (high : 0 ≤ upperGap w (if endpt then q else p)) : EdgeHasBlue w p q := by
  cases endpt
  · exact ⟨1, 0, by decide, by decide, by decide, by simpa using low, by simpa using high⟩
  · exact ⟨0, 1, by decide, by decide, by decide, by simpa using low, by simpa using high⟩

theorem combineNegative {a b l r : Int} (ha : 0 ≤ a) (hb : 0 ≤ b) (h : 0 < a + b)
    (hl : l < 0) (hr : r < 0) : a*l + b*r < 0 := by
  by_cases pa : 0 < a
  · have m := Int.mul_neg_of_pos_of_neg pa hl
    have n := Int.mul_nonpos_of_nonneg_of_nonpos hb (Int.le_of_lt hr)
    omega
  · have m := Int.mul_nonpos_of_nonneg_of_nonpos ha (Int.le_of_lt hl)
    have n := Int.mul_neg_of_pos_of_neg (by omega : 0 < b) hr
    omega

theorem edgeMissing {w : World} {p q : Vertex} (upper : Bool)
    (left : (if upper then upperGap w p else lowerGap w p) < 0)
    (right : (if upper then upperGap w q else lowerGap w q) < 0) :
    ¬ EdgeHasBlue w p q := by
  rintro ⟨a, b, ha, hb, hab, hlo, hhi⟩
  cases upper <;> simp at left right
  all_goals
    have impossible := combineNegative ha hb hab left right
    omega

def cornerChecks (e : Evidence) (i : Fin 4) (s t : Bool) : Prop :=
  0 < (lowerBand e i s t).lo ∧ 0 < (upperBand e i s t).lo

instance (e : Evidence) (i : Fin 4) (s t : Bool) : Decidable (cornerChecks e i s t) :=
  inferInstanceAs (Decidable (0 < (lowerBand e i s t).lo ∧ 0 < (upperBand e i s t).lo))

theorem sideSource {e : Evidence} {w : World} (h : Admits e w) (i : Fin 4) (s t : Bool)
    (checks : cornerChecks e i s t) :
    EdgeHasBlue w ((w.panels i).get s false) ((w.panels i).get s true) := by
  have dd := (h.2.2.2.2 i s t).1
  have l := gapPositive h.1 dd checks.1 (boundsLower h i s t)
  have u := gapPositive h.1 dd checks.2 (boundsUpper h i s t)
  cases t
  · exact atEnd false (Int.le_of_lt l) (Int.le_of_lt u)
  · exact atEnd true (Int.le_of_lt l) (Int.le_of_lt u)

theorem acceptedSource {e : Evidence} {w : World} (h : Admits e w) (i : Fin 4) (a b : Bool)
    (checks : cornerChecks e i false a ∧ cornerChecks e i true b) : answer w i :=
  ⟨sideSource h i false a checks.1, sideSource h i true b checks.2⟩

def missingBand (e : Evidence) (i : Fin 4) (s t high : Bool) : Band :=
  if high then upperBand e i s t else lowerBand e i s t

theorem rejectedSource {e : Evidence} {w : World} (h : Admits e w) (i : Fin 4) (s high : Bool)
    (checks : (missingBand e i s false high).hi < 0 ∧ (missingBand e i s true high).hi < 0) :
    ¬ answer w i := by
  have dl := (h.2.2.2.2 i s false).1
  have dr := (h.2.2.2.2 i s true).1
  have fit (t : Bool) : (missingBand e i s t high).fit (w.hden * ((w.panels i).get s t).den)
      (PointScale * (if high then upperGap w ((w.panels i).get s t) else lowerGap w ((w.panels i).get s t))) := by
    cases high
    · exact boundsLower h i s t
    · exact boundsUpper h i s t
  have missing := edgeMissing (w := w) high (gapNegative h.1 dl checks.1 (fit false))
    (gapNegative h.1 dr checks.2 (fit true))
  cases s
  · exact fun good => missing good.1
  · exact fun good => missing good.2

end ResinSections
