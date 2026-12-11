import Spec

namespace Annex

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

theorem boxSub {a b : V} {A B : Box} {s : Int}
    (h : A.contains s a) (j : B.contains s b) : (A.sub B).contains s (a.sub b) :=
  ⟨bandSub h.1 j.1, bandSub h.2.1 j.2.1, bandSub h.2.2 j.2.2⟩

theorem boxMix {a b : V} {A B : Box} {s n i : Int}
    (hs : 0≤s) (ha : A.contains s a) (hb : B.contains s b) :
    (Box.mix n i A B).contains s (V.mix n i a b) :=
  ⟨bandAdd (bandScale hs ha.1) (bandScale hs hb.1),
   bandAdd (bandScale hs ha.2.1) (bandScale hs hb.2.1),
   bandAdd (bandScale hs ha.2.2) (bandScale hs hb.2.2)⟩

theorem boxDot {a b : V} {A B : Box} {s t : Int}
    (hs : 0≤s) (ht : 0≤t) (ha : A.contains s a) (hb : B.contains t b) :
    (A.dot B).contains (s*t) (a.dot b) :=
  bandAdd (bandAdd (bandMul hs ht ha.1 hb.1) (bandMul hs ht ha.2.1 hb.2.1))
    (bandMul hs ht ha.2.2 hb.2.2)

theorem pointContains (v : V) : (Box.point v).contains 1 v := by
  simp [Box.point,Box.contains,Band.contains]

theorem bandLt {b : Band} {s x k : Int}
    (hs : 0<s) (h : b.contains s x) (gg : b.hi<k) : x<k*s :=
  Int.lt_of_le_of_lt h.2 (Int.mul_lt_mul_of_pos_right gg hs)

theorem bandGt {b : Band} {s x k : Int}
    (hs : 0<s) (h : b.contains s x) (gg : k<b.lo) : k*s<x :=
  Int.lt_of_lt_of_le (Int.mul_lt_mul_of_pos_right gg hs) h.1

theorem circleResidual {s : Site} {b : Source} {i j : Bool}
    (f : s.fits b) (h : Registered s) (hi : s.chooseWest=i) (hj : s.chooseEast=j) :
    (b.residual i j).contains s.scale ⟨0,0,0⟩ := by
  have ps := Int.le_of_lt f.1
  have side := boxMix (n:=20) (i:=7) ps (f.2.2.2.1 i).1 (f.2.2.2.1 j).2
  have center := boxMix (n:=20) (i:=0) ps f.2.2.1 f.2.2.1
  have both := boxSub side center
  unfold Registered Site.from Site.to at h
  rw [hi,hj] at h
  rw [h] at both
  simpa [Source.residual, V.mix,V.mul,V.sub] using both

theorem zeroExcluded {k : Band} {t : Int} (pos : 0<t)
    (bad : k.hi<0 ∨ 0<k.lo) : ¬ k.contains t 0 := by
  intro mid
  rcases bad with hl|hr
  · have hh := bandLt pos mid hl
    simp at hh
  · have hh := bandGt pos mid hr
    simp at hh

theorem sqNonneg (x : Int) : 0≤x*x := by
  by_cases h : 0≤x
  · exact Int.mul_nonneg h h
  · have h' : x≤0 := by omega
    exact Int.mul_nonneg_of_nonpos_of_nonpos h' h'

theorem sqMono {a b : Int} (ha : 0≤a) (h : a≤b) : a*a≤b*b := by
  have hb : 0≤b := by omega
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right h ha)
    (Int.mul_le_mul_of_nonneg_left h hb)

theorem vecSqNonneg (v : V) : 0≤v.sq := by
  unfold V.sq V.dot
  have hx := sqNonneg v.x
  have hy := sqNonneg v.y
  have hz := sqNonneg v.z
  omega

theorem dotMix (n i : Int) (a b c : V) :
    c.dot (V.mix n i a b) = (n-i)*(c.dot a)+i*(c.dot b) := by
  unfold V.dot V.mix
  simp only [Int.mul_add,Int.add_mul,Int.mul_assoc,Int.mul_left_comm,Int.mul_comm]
  omega

theorem dotSub (v a b : V) : v.dot (a.sub b)=v.dot a-v.dot b := by
  unfold V.dot V.sub
  simp only [Int.mul_sub]
  omega

theorem cauchy (a b : V) : (a.dot b)*(a.dot b) ≤ a.sq*b.sq := by
  have hx := sqNonneg (a.x*b.y-a.y*b.x)
  have hy := sqNonneg (a.y*b.z-a.z*b.y)
  have hz := sqNonneg (a.z*b.x-a.x*b.z)
  unfold V.sq V.dot
  simp only [Int.mul_add,Int.add_mul,Int.mul_sub,Int.sub_mul,Int.mul_assoc,Int.mul_left_comm,Int.mul_comm] at *
  omega

theorem compareRadius {n : V} {v : V} {l r : Int}
    (pl : 0<l) (pr : 0<r)
    (hn : n.sq≤l*l) (hd : l*r<n.dot v) : r*r≤v.sq := by
  by_cases h : r*r≤v.sq
  · exact h
  · exfalso
    have lo := sqMono (Int.le_of_lt (Int.mul_pos pl pr)) (Int.le_of_lt hd)
    have hi := cauchy n v
    have last := Int.mul_le_mul_of_nonneg_right hn (vecSqNonneg v)
    have final := Int.mul_lt_mul_of_pos_left (by omega : v.sq<r*r) (Int.mul_pos pl pl)
    have same : (l*r)*(l*r)=(l*l)*(r*r) := by ac_rfl
    omega

theorem noFromCap {a b u v : V} {r : Int}
    (ha : 0<(a.sub v).dot (v.sub u)) (hb : 0<(b.sub v).dot (v.sub u)) :
    ¬ Inside a b u v r := by
  rintro ⟨n,i,j,hn,hi,hi',hj,hj',west,east,dist⟩
  have t := Int.mul_pos (by omega : 0<n-i) ha
  have q := Int.mul_pos hi hb
  unfold weightedDot at east
  omega

theorem noFromPlane {a b u v normal : V} {r k mx mn : Int}
    (pr : 0<r) (pk : 0<k) (hunit : normal.sq≤k*k)
    (hsep : k*r<mn-mx)
    (ua : normal.dot a≥mn) (ub : normal.dot b≥mn)
    (hu : normal.dot u≤mx) (hv : normal.dot v≤mx) :
    ¬ Inside a b u v r := by
  rintro ⟨n,i,j,hn,hi,hi',hj,hj',_,_,rad⟩
  have la := Int.mul_le_mul_of_nonneg_left ua (by omega : 0≤n-i)
  have lb := Int.mul_le_mul_of_nonneg_left ub (Int.le_of_lt hi)
  have lu := Int.mul_le_mul_of_nonneg_left hu (by omega : 0≤n-j)
  have lv := Int.mul_le_mul_of_nonneg_left hv hj
  have margin := Int.mul_lt_mul_of_pos_left hsep hn
  have identity₁ : (n-i)*mn+i*mn=n*mn := by rw [Int.sub_mul]; omega
  have identity₂ : (n-j)*mx+j*mx=n*mx := by rw [Int.sub_mul]; omega
  have identity₃ : n*(k*r)=k*(n*r) := by ac_rfl
  rw [identity₃, Int.mul_sub] at margin
  have gt : k*(n*r) < normal.dot ((V.mix n i a b).sub (V.mix n j u v)) := by
    rw [dotSub,dotMix,dotMix]
    omega
  have outside := compareRadius pk (Int.mul_pos hn pr) hunit gt
  omega

theorem weightedForPositive {n i : Int} {a b : Int}
    (w : 0<i) (wi : i<n) (x : 0<a) (y : 0<b) : 0<(n-i)*a+i*b := by
  exact Int.add_pos (Int.mul_pos (by omega) x) (Int.mul_pos w y)

theorem weighedRange {A B U D : Box} {a b u d : V} {s n i : Int}
    (ps : 0≤s) (ha : A.contains s a) (hb : B.contains s b)
    (hu : U.contains s u) (hd : D.contains s d) :
    (((A.sub U).dot D).scale (n-i) |>.add (((B.sub U).dot D).scale i)).contains
      (s*s) (weightedDot n i a b u d) := by
  exact bandAdd (bandScale (Int.mul_nonneg ps ps) (boxDot ps ps (boxSub ha hu) hd))
    (bandScale (Int.mul_nonneg ps ps) (boxDot ps ps (boxSub hb hu) hd))


def dotFor (n i : Int) (a b u d : Box) : Band :=
  (((a.sub u).dot d).scale (n-i)).add (((b.sub u).dot d).scale i)

def pointDiff (n i j : Int) (A B U V : Box) : Box :=
  (Box.mix n i A B).sub (Box.mix n j U V)

def pointNorm (n i j : Int) (A B U V : Box) : Band :=
  let d := pointDiff n i j A B U V
  d.dot d

def radiusNorm (n : Int) (r : Band) : Band :=
  (r.scale n).mul (r.scale n)

theorem checkedHit {a b u v : V} {A B U Z : Box} {s r n i j : Int} {R : Band}
    (hs : 0<s) (ha : A.contains s a) (hb : B.contains s b)
    (hu : U.contains s u) (hv : Z.contains s v) (hr : R.contains s r)
    (hn : 0<n) (hi : 0<i) (hin : i<n) (hj : 0≤j) (hjn : j≤n)
    (low : 0<(dotFor n i A B U (Z.sub U)).lo)
    (high : (dotFor n i A B Z (Z.sub U)).hi < 0)
    (near : (pointNorm n i j A B U Z).hi < (radiusNorm n R).lo) :
    Inside a b u v r := by
  have ps := Int.le_of_lt hs
  have ps2 := Int.mul_pos hs hs
  have axis := boxSub hv hu
  have l := bandGt ps2 (weighedRange (n:=n) (i:=i) ps ha hb hu axis) low
  have h := bandLt ps2 (weighedRange (n:=n) (i:=i) ps ha hb hv axis) high
  have diff := boxSub (boxMix (n:=n) (i:=i) ps ha hb)
    (boxMix (n:=n) (i:=j) ps hu hv)
  have d := boxDot ps ps diff diff
  have rnow := bandScale (k:=n) ps hr
  have r₂ := bandMul ps ps rnow rnow
  have bnd := bandLt ps2 d near
  have smaller := Int.lt_of_lt_of_le bnd r₂.1
  exact ⟨n,i,j,hn,hi,hin,hj,hjn,by simpa using l,by simpa using h,smaller⟩

theorem checkedCap {a b u v : V} {A B U Z : Box} {s r : Int}
    (hs : 0<s) (ha : A.contains s a) (hb : B.contains s b)
    (hu : U.contains s u) (hv : Z.contains s v)
    (ga : 0<((A.sub Z).dot (Z.sub U)).lo)
    (gb : 0<((B.sub Z).dot (Z.sub U)).lo) :
    ¬ Inside a b u v r := by
  have ps := Int.le_of_lt hs
  have ps2 := Int.mul_pos hs hs
  have axis := boxSub hv hu
  have a' := bandGt ps2 (boxDot ps ps (boxSub ha hv) axis) ga
  have b' := bandGt ps2 (boxDot ps ps (boxSub hb hv) axis) gb
  exact noFromCap (by simpa using a') (by simpa using b')

def lowProj (n : V) (a b : Box) : Int :=
  min ((Box.point n).dot a).lo ((Box.point n).dot b).lo

def highProj (n : V) (a b : Box) : Int :=
  max ((Box.point n).dot a).hi ((Box.point n).dot b).hi

theorem checkedPlane {a b u v : V} {A B U Z : Box} {s r k : Int}
    {R : Band} {normal : V}
    (hs : 0<s) (ha : A.contains s a) (hb : B.contains s b)
    (hu : U.contains s u) (hv : Z.contains s v) (hr : R.contains s r)
    (kp : 0<k) (ku : normal.sq≤k*k) (rad : 0<R.lo)
    (sep : k*R.hi < lowProj normal A B - highProj normal U Z) :
    ¬ Inside a b u v r := by
  let mn := lowProj normal A B * s
  let mx := highProj normal U Z * s
  have unit := pointContains normal
  have ps := Int.le_of_lt hs
  have ha' := (boxDot (by decide : (0:Int)≤1) ps unit ha).1
  have hb' := (boxDot (by decide : (0:Int)≤1) ps unit hb).1
  have hu' := (boxDot (by decide : (0:Int)≤1) ps unit hu).2
  have hv' := (boxDot (by decide : (0:Int)≤1) ps unit hv).2
  simp only [Int.one_mul] at ha' hb' hu' hv'
  have aLo : mn≤normal.dot a :=
    Int.le_trans (Int.mul_le_mul_of_nonneg_right (Int.min_le_left _ _) ps) ha'
  have bLo : mn≤normal.dot b :=
    Int.le_trans (Int.mul_le_mul_of_nonneg_right (Int.min_le_right _ _) ps) hb'
  have uHi : normal.dot u≤mx :=
    Int.le_trans hu' (Int.mul_le_mul_of_nonneg_right (Int.le_max_left _ _) ps)
  have vHi : normal.dot v≤mx :=
    Int.le_trans hv' (Int.mul_le_mul_of_nonneg_right (Int.le_max_right _ _) ps)
  have rl := Int.mul_pos rad hs
  have rpos := Int.lt_of_lt_of_le rl hr.1
  have kR := Int.mul_le_mul_of_nonneg_left hr.2 (Int.le_of_lt kp)
  have gap := Int.mul_lt_mul_of_pos_right sep hs
  rw [Int.sub_mul,Int.mul_assoc] at gap
  exact noFromPlane rpos kp ku (Int.lt_of_le_of_lt kR gap) aLo bLo uHi vHi

end Annex
