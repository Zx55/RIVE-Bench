import Spec

namespace Hoist

open SpatialProofs (Interval)

def plus (a b : Interval) : Interval := ⟨a.lo + b.lo, a.hi + b.hi⟩
def minus (a b : Interval) : Interval := ⟨a.lo - b.hi, a.hi - b.lo⟩
def singleton (a : Int) : Interval := ⟨a, a⟩

def product (a b : Interval) : Interval :=
  ⟨min (min (a.lo * b.lo) (a.hi * b.lo)) (min (a.lo * b.hi) (a.hi * b.hi)),
   max (max (a.lo * b.lo) (a.hi * b.lo)) (max (a.lo * b.hi) (a.hi * b.hi))⟩

theorem memPlus {a b : Interval} {x y : Int}
    (hx : a.Contains x) (hy : b.Contains y) : (plus a b).Contains (x + y) := by
  rcases hx with ⟨xa, xb⟩
  rcases hy with ⟨ya, yb⟩
  exact ⟨by change a.lo + b.lo ≤ x + y; omega, by change x + y ≤ a.hi + b.hi; omega⟩

theorem memMinus {a b : Interval} {x y : Int}
    (hx : a.Contains x) (hy : b.Contains y) : (minus a b).Contains (x - y) := by
  rcases hx with ⟨xa, xb⟩
  rcases hy with ⟨ya, yb⟩
  exact ⟨by change a.lo - b.hi ≤ x - y; omega, by change x - y ≤ a.hi - b.lo; omega⟩

theorem memSingleton (v : Int) : (singleton v).Contains v := ⟨Int.le_refl _, Int.le_refl _⟩

private theorem scaledBy {a : Interval} {x : Int} (h : a.Contains x) (s : Int) :
    min (a.lo * s) (a.hi * s) ≤ x * s ∧ x * s ≤ max (a.lo * s) (a.hi * s) := by
  by_cases hs : 0 ≤ s
  · exact ⟨Int.le_trans (Int.min_le_left _ _) (Int.mul_le_mul_of_nonneg_right h.1 hs),
            Int.le_trans (Int.mul_le_mul_of_nonneg_right h.2 hs) (Int.le_max_right _ _)⟩
  · exact ⟨Int.le_trans (Int.min_le_right _ _) (Int.mul_le_mul_of_nonpos_right h.2 (by omega)),
            Int.le_trans (Int.mul_le_mul_of_nonpos_right h.1 (by omega)) (Int.le_max_left _ _)⟩

theorem memProduct {a b : Interval} {x y : Int}
    (hx : a.Contains x) (hy : b.Contains y) : (product a b).Contains (x * y) := by
  have lo := scaledBy hx b.lo
  have hi := scaledBy hx b.hi
  have step := scaledBy hy x
  rw [Int.mul_comm b.lo x, Int.mul_comm b.hi x, Int.mul_comm y x] at step
  exact ⟨Int.le_trans
            (Int.le_min.mpr
              ⟨Int.le_trans (Int.min_le_left _ _) lo.1,
               Int.le_trans (Int.min_le_right _ _) hi.1⟩)
            step.1,
          Int.le_trans step.2
            (Int.max_le.mpr
              ⟨Int.le_trans lo.2 (Int.le_max_left _ _),
               Int.le_trans hi.2 (Int.le_max_right _ _)⟩)⟩

def boxSub (a b : Box) : Box := ⟨minus a.x b.x, minus a.y b.y⟩
def boxDet (a b : Box) : Interval := minus (product a.x b.y) (product a.y b.x)
def boxNorm (a : Box) : Interval := plus (product a.x a.x) (product a.y a.y)

theorem memSub {a b : Box} {x y : Vec} (hx : a.Contains x) (hy : b.Contains y) :
    (boxSub a b).Contains (sub x y) := ⟨memMinus hx.1 hy.1, memMinus hx.2 hy.2⟩

theorem memDet {a b : Box} {x y : Vec} (hx : a.Contains x) (hy : b.Contains y) :
    (boxDet a b).Contains (det x y) :=
  memMinus (memProduct hx.1 hy.2) (memProduct hx.2 hy.1)

theorem memNorm {a : Box} {x : Vec} (hx : a.Contains x) :
    (boxNorm a).Contains (squared x) :=
  memPlus (memProduct hx.1 hx.1) (memProduct hx.2 hx.2)

private theorem equalRadiusEquation (a b c : Vec)
    (equal : squared (sub a c) = squared (sub b c)) :
    squared a - squared b = 2 * dot (sub a b) c := by
  simp only [squared, dot, sub, Int.mul_sub, Int.sub_mul] at equal ⊢
  simp only [Int.mul_comm, Int.mul_left_comm, Int.mul_assoc] at equal ⊢
  omega

private theorem solveEquations (a b c : Vec) (f g : Int)
    (hf : f = 2 * dot a c) (hg : g = 2 * dot b c) :
    2 * det a b * c.x = f * b.y - a.y * g ∧
    2 * det a b * c.y = a.x * g - f * b.x := by
  rw [hf, hg]
  simp only [det, dot, Int.mul_add, Int.add_mul, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
  omega

private theorem translatedDet (a b c : Vec) :
    det (sub a c) (sub b c) = det a b + det c (sub a b) := by
  simp only [det, sub, Int.mul_sub, Int.sub_mul]
  simp only [Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
  omega

theorem memTranslatedDet {as bs cs : Box} {a b c : Vec}
    (ha : as.Contains a) (hb : bs.Contains b) (hc : cs.Contains c) :
    (plus (boxDet as bs) (boxDet cs (boxSub as bs))).Contains (det (sub a c) (sub b c)) := by
  rw [translatedDet]
  exact memPlus (memDet ha hb) (memDet hc (memSub ha hb))

structure CenterFraction where
  den : Interval
  x : Interval
  y : Interval

def centerFraction (bs : Mark → Box) : CenterFraction :=
  let a := boxSub (bs .p3) (bs .p2)
  let b := boxSub (bs .p1) (bs .p2)
  let f := minus (boxNorm (bs .p3)) (boxNorm (bs .p2))
  let g := minus (boxNorm (bs .p1)) (boxNorm (bs .p2))
  ⟨product (singleton 2) (boxDet a b),
   minus (product f b.y) (product a.y g),
   minus (product a.x g) (product f b.x)⟩

def fractionFits (den num span : Interval) : Prop :=
  (product (singleton span.lo) den).hi ≤ num.lo ∧
  num.hi ≤ (product (singleton span.hi) den).lo

instance (den num span : Interval) : Decidable (fractionFits den num span) := by
  unfold fractionFits
  infer_instance

def centerFits (bs : Mark → Box) (pivot : Box) : Prop :=
  let band := centerFraction bs
  0 < band.den.lo ∧ fractionFits band.den band.x pivot.x ∧
    fractionFits band.den band.y pivot.y

instance (bs : Mark → Box) (pivot : Box) : Decidable (centerFits bs pivot) := by
  unfold centerFits
  infer_instance

private theorem ratioMem {den num span : Interval} {d v : Int}
    (positive : 0 < den.lo) (hd : den.Contains d) (hv : num.Contains (d * v))
    (certificate : fractionFits den num span) : span.Contains v := by
  have lo := (memProduct (memSingleton span.lo) hd).2
  have hi := (memProduct (memSingleton span.hi) hd).1
  have lower := Int.le_trans lo (Int.le_trans certificate.1 hv.1)
  have upper := Int.le_trans hv.2 (Int.le_trans certificate.2 hi)
  have hdpos : 0 < d := Int.lt_of_lt_of_le positive hd.1
  rw [Int.mul_comm d v] at lower upper
  constructor
  · by_cases h : span.lo ≤ v
    · exact h
    · have contra := Int.mul_lt_mul_of_pos_right (show v < span.lo by omega) hdpos
      omega
  · by_cases h : v ≤ span.hi
    · exact h
    · have contra := Int.mul_lt_mul_of_pos_right (show span.hi < v by omega) hdpos
      omega

theorem boundedCenter {bs : Mark → Box} {pivot : Box} {w : World}
    (observations : Admissible bs w) (certificate : centerFits bs pivot) :
    pivot.Contains w.pivot := by
  let a := sub (w.point .p3) (w.point .p2)
  let b := sub (w.point .p1) (w.point .p2)
  let f := squared (w.point .p3) - squared (w.point .p2)
  let g := squared (w.point .p1) - squared (w.point .p2)
  have solution := solveEquations a b w.pivot f g
    (equalRadiusEquation _ _ _ observations.1.1)
    (equalRadiusEquation _ _ _ observations.1.2)
  have pa := memSub (observations.2 .p3) (observations.2 .p2)
  have pb := memSub (observations.2 .p1) (observations.2 .p2)
  have pf := memMinus (memNorm (observations.2 .p3)) (memNorm (observations.2 .p2))
  have pg := memMinus (memNorm (observations.2 .p1)) (memNorm (observations.2 .p2))
  have den := memProduct (memSingleton 2) (memDet pa pb)
  have x := memMinus (memProduct pf pb.2) (memProduct pa.2 pg)
  have y := memMinus (memProduct pa.1 pg) (memProduct pf pb.1)
  change (centerFraction bs).x.Contains (f * b.y - a.y * g) at x
  change (centerFraction bs).y.Contains (a.x * g - f * b.x) at y
  rw [← solution.1] at x
  rw [← solution.2] at y
  exact ⟨ratioMem certificate.1 den x certificate.2.1,
         ratioMem certificate.1 den y certificate.2.2⟩

def bearing (a b pivot : Box) : Interval :=
  plus (boxDet a b) (boxDet pivot (boxSub a b))

def radial (shot pad pivot : Box) : Interval :=
  minus (boxNorm (boxSub shot pivot)) (boxNorm (boxSub pad pivot))

def checkedTrue (bs : Mark → Box) (pivot : Box) (pad : Mark) : Prop :=
  0 ≤ (radial (bs .p2) (bs pad) pivot).lo ∧
  0 ≤ (bearing (bs .start) (bs pad) pivot).lo ∧
  0 ≤ (bearing (bs pad) (bs .stop) pivot).lo

instance (bs : Mark → Box) (pivot : Box) (pad : Mark) : Decidable (checkedTrue bs pivot pad) := by
  unfold checkedTrue
  infer_instance

def checkedFalse (bs : Mark → Box) (pivot : Box) (pad : Mark) : Prop :=
  (radial (bs .p2) (bs pad) pivot).hi < 0 ∨
  (bearing (bs .start) (bs pad) pivot).hi < 0 ∨
  (bearing (bs pad) (bs .stop) pivot).hi < 0

instance (bs : Mark → Box) (pivot : Box) (pad : Mark) : Decidable (checkedFalse bs pivot pad) := by
  unfold checkedFalse
  infer_instance

theorem soundSweep {bs : Mark → Box} {pivot : Box} {w : World}
    (observations : Admissible bs w) (center : centerFits bs pivot)
    (certificate : 0 < (bearing (bs .start) (bs .stop) pivot).lo) :
    MinorSweep w :=
  Int.lt_of_lt_of_le certificate
    (memTranslatedDet (observations.2 .start) (observations.2 .stop)
      (boundedCenter observations center)).1

theorem soundTrue {bs : Mark → Box} {pivot : Box} {pad : Mark} {w : World}
    (observations : Admissible bs w) (center : centerFits bs pivot)
    (certificate : checkedTrue bs pivot pad) : option w pad := by
  have hc := boundedCenter observations center
  have radialBound := memMinus (memNorm (memSub (observations.2 .p2) hc))
    (memNorm (memSub (observations.2 pad) hc))
  have radius := Int.le_trans certificate.1 radialBound.1
  exact ⟨by omega,
    Int.le_trans certificate.2.1 (memTranslatedDet (observations.2 .start) (observations.2 pad) hc).1,
    Int.le_trans certificate.2.2 (memTranslatedDet (observations.2 pad) (observations.2 .stop) hc).1⟩

theorem soundFalse {bs : Mark → Box} {pivot : Box} {pad : Mark} {w : World}
    (observations : Admissible bs w) (center : centerFits bs pivot)
    (certificate : checkedFalse bs pivot pad) : ¬ option w pad := by
  intro reachable
  have hc := boundedCenter observations center
  rcases certificate with radialFail | startFail | stopFail
  · have radialBound := memMinus (memNorm (memSub (observations.2 .p2) hc))
      (memNorm (memSub (observations.2 pad) hc))
    have bad := Int.lt_of_le_of_lt radialBound.2 radialFail
    have good := reachable.1
    omega
  · have fail := Int.lt_of_le_of_lt
      (memTranslatedDet (observations.2 .start) (observations.2 pad) hc).2 startFail
    have good := reachable.2.1
    omega
  · have fail := Int.lt_of_le_of_lt
      (memTranslatedDet (observations.2 pad) (observations.2 .stop) hc).2 stopFail
    have good := reachable.2.2
    omega

/-- Clearing a positive denominator gives a rational vector in the swept cone. -/
def Cone (start stop point : Vec) : Prop :=
  ∃ den a b : Int, 0 < den ∧ 0 ≤ a ∧ 0 ≤ b ∧
    den * point.x = a * start.x + b * stop.x ∧
    den * point.y = a * start.y + b * stop.y

theorem coneHalfPlanes {start stop point : Vec} (turn : 0 < det start stop) :
    (0 ≤ det start point ∧ 0 ≤ det point stop) ↔ Cone start stop point := by
  constructor
  · rintro ⟨first, last⟩
    refine ⟨det start stop, det point stop, det start point, turn, last, first, ?_, ?_⟩
    all_goals
      simp only [det, Int.mul_sub, Int.sub_mul]
      simp only [Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
      omega
  · rintro ⟨den, a, b, positive, ha, hb, x, y⟩
    have hfirst : den * det start point = b * det start stop := by
      calc
        den * det start point = start.x * (den * point.y)
            - start.y * (den * point.x) := by
          simp only [det, Int.mul_sub, Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
        _ = b * det start stop := by
          rw [x, y]
          simp only [det, Int.mul_add, Int.mul_sub]
          simp only [Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
          omega
    have hlast : den * det point stop = a * det start stop := by
      calc
        den * det point stop = (den * point.x) * stop.y
            - (den * point.y) * stop.x := by
          simp only [det, Int.mul_sub, Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
        _ = a * det start stop := by
          rw [x, y]
          simp only [det, Int.add_mul, Int.mul_sub]
          simp only [Int.mul_comm, Int.mul_left_comm, Int.mul_assoc]
          omega
    constructor
    · by_cases h : 0 ≤ det start point
      · exact h
      · have negative := Int.mul_lt_mul_of_pos_left (show det start point < 0 by omega) positive
        have nonnegative := Int.mul_nonneg hb (Int.le_of_lt turn)
        simp only [Int.mul_zero] at negative
        omega
    · by_cases h : 0 ≤ det point stop
      · exact h
      · have negative := Int.mul_lt_mul_of_pos_left (show det point stop < 0 by omega) positive
        have nonnegative := Int.mul_nonneg ha (Int.le_of_lt turn)
        simp only [Int.mul_zero] at negative
        omega

theorem optionFromCone (w : World) (pad : Mark) (turn : MinorSweep w) :
    option w pad ↔
      squared (sub (w.point pad) w.pivot) ≤ squared (sub (w.point .p2) w.pivot) ∧
      Cone (sub (w.point .start) w.pivot) (sub (w.point .stop) w.pivot)
        (sub (w.point pad) w.pivot) := by
  unfold option
  rw [coneHalfPlanes turn]

end Hoist
