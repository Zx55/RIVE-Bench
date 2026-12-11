import Spec

namespace PrismCradle

open SpatialProofs (Interval)

theorem addBand {a b : Interval} {d u v : Int} (hu : InBand a d u)
    (hv : InBand b d v) : InBand (intAdd a b) d (u + v) := by
  unfold InBand intAdd at *
  simp only [Int.add_mul]
  omega

theorem subBand {a b : Interval} {d u v : Int} (hu : InBand a d u)
    (hv : InBand b d v) : InBand (intSub a b) d (u - v) := by
  unfold InBand intSub at *
  simp only [Int.sub_mul]
  omega

private theorem affineFloor {c x l h z : Int} (hl : l ≤ x) (hh : x ≤ h)
    (atLow : z ≤ c * l) (atHigh : z ≤ c * h) : z ≤ c * x := by
  by_cases s : 0 ≤ c
  · exact Int.le_trans atLow (Int.mul_le_mul_of_nonneg_left hl s)
  · exact Int.le_trans atHigh (Int.mul_le_mul_of_nonpos_left (by omega) hh)

private theorem affineCeil {c x l h z : Int} (hl : l ≤ x) (hh : x ≤ h)
    (atLow : c * l ≤ z) (atHigh : c * h ≤ z) : c * x ≤ z := by
  by_cases s : 0 ≤ c
  · exact Int.le_trans (Int.mul_le_mul_of_nonneg_left hh s) atHigh
  · exact Int.le_trans (Int.mul_le_mul_of_nonpos_left (by omega) hl) atLow

private theorem scaleProductLo {l a b d : Int}
    (h : l ≤ a * b) (hd : 0 ≤ d) : l * (d * d) ≤ (a * d) * (b * d) := by
  have scaled := Int.mul_le_mul_of_nonneg_right h (Int.mul_nonneg hd hd)
  have move : (a * d) * (b * d) = (a * b) * (d * d) := by ac_rfl
  rw [move]
  exact scaled

private theorem scaleProductHi {h a b d : Int}
    (h' : a * b ≤ h) (hd : 0 ≤ d) : (a * d) * (b * d) ≤ h * (d * d) := by
  have scaled := Int.mul_le_mul_of_nonneg_right h' (Int.mul_nonneg hd hd)
  have move : (a * d) * (b * d) = (a * b) * (d * d) := by ac_rfl
  rw [move]
  exact scaled

theorem mulBand {a b : Interval} {d u v : Int} (hd : 0 ≤ d)
    (hu : InBand a d u) (hv : InBand b d v) : InBand (intMul a b) (d * d) (u * v) := by
  let k := intMul a b
  have l₀ : k.lo ≤ a.lo * b.lo := Int.le_trans (Int.min_le_left _ _) (Int.min_le_left _ _)
  have l₁ : k.lo ≤ a.lo * b.hi := Int.le_trans (Int.min_le_left _ _) (Int.min_le_right _ _)
  have l₂ : k.lo ≤ a.hi * b.lo := Int.le_trans (Int.min_le_right _ _) (Int.min_le_left _ _)
  have l₃ : k.lo ≤ a.hi * b.hi := Int.le_trans (Int.min_le_right _ _) (Int.min_le_right _ _)
  have h₀ : a.lo * b.lo ≤ k.hi := Int.le_trans (Int.le_max_left _ _) (Int.le_max_left _ _)
  have h₁ : a.lo * b.hi ≤ k.hi := Int.le_trans (Int.le_max_right _ _) (Int.le_max_left _ _)
  have h₂ : a.hi * b.lo ≤ k.hi := Int.le_trans (Int.le_max_left _ _) (Int.le_max_right _ _)
  have h₃ : a.hi * b.hi ≤ k.hi := Int.le_trans (Int.le_max_right _ _) (Int.le_max_right _ _)
  have lowLeft := affineFloor hv.1 hv.2 (scaleProductLo l₀ hd) (scaleProductLo l₁ hd)
  have lowRight := affineFloor hv.1 hv.2 (scaleProductLo l₂ hd) (scaleProductLo l₃ hd)
  have highLeft := affineCeil hv.1 hv.2 (scaleProductHi h₀ hd) (scaleProductHi h₁ hd)
  have highRight := affineCeil hv.1 hv.2 (scaleProductHi h₂ hd) (scaleProductHi h₃ hd)
  rw [Int.mul_comm (a.lo * d) v] at lowLeft highLeft
  rw [Int.mul_comm (a.hi * d) v] at lowRight highRight
  have lower := affineFloor hu.1 hu.2 lowLeft lowRight
  have upper := affineCeil hu.1 hu.2 highLeft highRight
  rw [Int.mul_comm v u] at lower upper
  exact ⟨lower, upper⟩

private theorem oneOrientInBand {a b p : Box} {d : Int} {x y z : Pt}
    (hd : 0 ≤ d) (hx : a.Holds d x) (hy : b.Holds d y) (hz : p.Holds d z) :
    InBand (oneOrientBand a b p) (d * d) (orient x y z) :=
  subBand (mulBand hd (subBand hy.1 hx.1) (subBand hz.2 hx.2))
    (mulBand hd (subBand hy.2 hx.2) (subBand hz.1 hx.1))

private theorem cycleOrient (a b p : Pt) : orient a b p = orient b p a := by
  simp only [orient, Int.mul_sub, Int.sub_mul, Int.mul_comm]
  omega

private theorem bandsMeet {a b : Interval} {d n : Int}
    (ha : InBand a d n) (hb : InBand b d n) : InBand (meet a b) d n := by
  unfold InBand meet at *
  constructor
  · change (max a.lo b.lo) * d ≤ n
    rw [Int.max_def]
    split <;> first | exact ha.1 | exact hb.1
  · change n ≤ (min a.hi b.hi) * d
    rw [Int.min_def]
    split <;> first | exact ha.2 | exact hb.2

theorem orientInBand {a b p : Box} {d : Int} {x y z : Pt}
    (hd : 0 ≤ d) (hx : a.Holds d x) (hy : b.Holds d y) (hz : p.Holds d z) :
    InBand (orientBand a b p) (d * d) (orient x y z) := by
  have fixed := oneOrientInBand hd hx hy hz
  have first := oneOrientInBand hd hy hz hx
  have second := oneOrientInBand hd hz hx hy
  rw [← cycleOrient x y z] at first
  rw [← cycleOrient y z x, ← cycleOrient x y z] at second
  exact bandsMeet fixed (bandsMeet first second)

theorem positiveSide {i : Interval} {d n : Int}
    (h : InBand i (d * d) n) (hd : 0 < d) (lo : 0 < i.lo) : 0 < n :=
  Int.lt_of_lt_of_le (Int.mul_pos lo (Int.mul_pos hd hd)) h.1

theorem nonpositiveSide {i : Interval} {d n : Int}
    (h : InBand i (d * d) n) (hd : 0 < d) (hi : i.hi ≤ 0) : n ≤ 0 :=
  Int.le_trans h.2 (Int.mul_nonpos_of_nonpos_of_nonneg hi (Int.mul_nonneg (by omega) (by omega)))

theorem insideOfGuard {t : TriangleBands} {p : Box} {a : Triangle} {b : Pt} {d : Int}
    (hd : 0 < d) (ha : t.Holds d a) (hb : p.Holds d b) (g : guardInside t p) :
    containsStrict a b :=
  ⟨positiveSide (orientInBand (by omega) ha.1 ha.2.1 ha.2.2) hd g.1,
   positiveSide (orientInBand (by omega) ha.1 ha.2.1 hb) hd g.2.1,
   positiveSide (orientInBand (by omega) ha.2.1 ha.2.2 hb) hd g.2.2.1,
   positiveSide (orientInBand (by omega) ha.2.2 ha.1 hb) hd g.2.2.2⟩

theorem outsideOfGuard {t : TriangleBands} {p : Box} {a : Triangle} {b : Pt} {d : Int}
    (hd : 0 < d) (ha : t.Holds d a) (hb : p.Holds d b) (g : guardOutside t p) :
    ¬ containsStrict a b := by
  intro con
  unfold guardOutside at g
  rcases g with ga | gb | gc
  · exact (Int.not_lt.mpr (nonpositiveSide (orientInBand (by omega) ha.1 ha.2.1 hb) hd ga)) con.2.1
  · exact (Int.not_lt.mpr (nonpositiveSide (orientInBand (by omega) ha.2.1 ha.2.2 hb) hd gb)) con.2.2.1
  · exact (Int.not_lt.mpr (nonpositiveSide (orientInBand (by omega) ha.2.2 ha.1 hb) hd gc)) con.2.2.2

theorem jointBand {a b : Interval} {d x : Int} (hd : 0 < d)
    (ha : InBand a d x) (hb : InBand b d x) : a.disjoint b = false := by
  unfold Interval.disjoint
  apply decide_eq_false
  intro h
  rcases h with left | right
  · have apart := Int.mul_lt_mul_of_pos_right left hd
    have lo := hb.1
    have hi := ha.2
    omega
  · have apart := Int.mul_lt_mul_of_pos_right right hd
    have lo := ha.1
    have hi := hb.2
    omega

theorem observationAllowed {e : Evidence} {w : World} {p : Phase}
    (hd : 0 < w.denominator) (obs : phaseObservation e w p) :
    allowed (e.optics p) w.active = true := by
  unfold phaseObservation at obs
  have sx := addBand obs.1.1 obs.2.1.1
  have sy := addBand obs.1.2 obs.2.1.2
  have hx := jointBand hd sx obs.2.2.1
  have hy := jointBand hd sy obs.2.2.2
  unfold allowed
  rw [hx, hy]
  rfl

theorem commonPort {e : Evidence} {w : World} {p : Port}
    (h : Admits e w)
    (unique : ∀ q, (allowed (e.optics .amber) q && allowed (e.optics .teal) q) = true → q = p) :
    w.active = p := by
  apply unique
  rw [observationAllowed h.1 h.2.1, observationAllowed h.1 h.2.2.1]
  rfl

theorem proveChoice {e : Evidence} {w : World} {p : Port} {i : Fin 4}
    (h : Admits e w) (port : w.active = p)
    (guard : guardInside (e.triangles i) (e.cradleCenters i p)) : answer w i := by
  have pair := h.2.2.2 i
  rw [port] at pair
  unfold answer
  rw [port]
  exact insideOfGuard h.1 pair.2 pair.1 guard

theorem rejectChoice {e : Evidence} {w : World} {p : Port} {i : Fin 4}
    (h : Admits e w) (port : w.active = p)
    (guard : guardOutside (e.triangles i) (e.cradleCenters i p)) : ¬ answer w i := by
  have pair := h.2.2.2 i
  rw [port] at pair
  unfold answer
  rw [port]
  exact outsideOfGuard h.1 pair.2 pair.1 guard

theorem clearChoice {e : Evidence} {w : World} {i : Fin 4}
    (h : FitAdmits e w) (guard : (e.clearance i).safe) : (w.clearance i).fits := by
  have hpos := h.1.1
  obtain ⟨⟨ol, oh⟩, ⟨rl, rh⟩, ⟨bl, bh⟩⟩ := h.2 i
  obtain ⟨ga, gb⟩ := guard
  have a := Int.mul_lt_mul_of_pos_right ga hpos
  have b := Int.mul_lt_mul_of_pos_right gb hpos
  simp only [Int.add_mul, Int.neg_mul] at a b
  unfold Clearance.fits
  omega

theorem clipChoice {e : Evidence} {w : World} {i : Fin 4}
    (h : FitAdmits e w) (guard : (e.clearance i).clips) : ¬ (w.clearance i).fits := by
  have hpos := h.1.1
  obtain ⟨⟨ol, oh⟩, ⟨rl, rh⟩, ⟨bl, bh⟩⟩ := h.2 i
  intro fit
  obtain ⟨fa, fb⟩ := fit
  rcases guard with ga | gb
  · have a := Int.mul_le_mul_of_nonneg_right ga (by omega : 0 ≤ w.denominator)
    simp only [Int.add_mul] at a
    omega
  · have b := Int.mul_le_mul_of_nonneg_right gb (by omega : 0 ≤ w.denominator)
    simp only [Int.add_mul, Int.neg_mul] at b
    omega

end PrismCradle
