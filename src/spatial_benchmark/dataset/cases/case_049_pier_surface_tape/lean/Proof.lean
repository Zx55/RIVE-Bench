import Spec

namespace PierTape

set_option maxHeartbeats 5000000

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

def Band.add (a b : Band) : Band := ⟨a.lo+b.lo,a.hi+b.hi⟩

theorem fitsAdd {a b : Band} {q x y : Int} (h : a.fit q x) (j : b.fit q y) :
    (a.add b).fit q (x+y) := by
  unfold Band.fit Band.add at *
  simp only [Int.add_mul]
  omega

def Band.times (a : Band) (c : Int) : Band :=
  if 0 ≤ c then ⟨a.lo*c,a.hi*c⟩ else ⟨a.hi*c,a.lo*c⟩

theorem fitsTimes {a : Band} {p x c : Int} (h : a.fit p x) : (a.times c).fit p (x*c) := by
  unfold Band.fit Band.times at *
  split
  · rename_i hs
    constructor
    · simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right h.1 hs
    · simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonneg_right h.2 hs
  · rename_i hs
    have nonpos : c ≤ 0 := by omega
    constructor
    · simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonpos_right h.2 nonpos
    · simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using Int.mul_le_mul_of_nonpos_right h.1 nonpos

def evaluateBand (e : Evidence) (terms : List (Fin 7 × Int)) : Band :=
  match terms with
  | [] => ⟨0,0⟩
  | (j,c)::tail => ((e.geom j).times c).add (evaluateBand e tail)

theorem evaluateFits {e : Evidence} {w : World} (obs : Admits e w) (t : List (Fin 7 × Int)) :
    (evaluateBand e t).fit w.scale (evaluate w.geom t) := by
  induction t with
  | nil => simp [evaluateBand, evaluate, Band.fit]
  | cons pair tail ih =>
    rcases pair with ⟨j,c⟩
    exact fitsAdd (fitsTimes (obs.2.1 j)) ih

def deltaBand (e : Evidence) (r : Fin 9) : XY Band :=
  ⟨evaluateBand e (horizontal r), evaluateBand e (vertical r)⟩

def lengthBand (e : Evidence) (r : Fin 9) : Band :=
  let d := deltaBand e r
  (d.x.mul d.x).add (d.z.mul d.z)

theorem measuredLength {e : Evidence} {w : World} (obs : Admits e w) (r : Fin 9) :
    (lengthBand e r).fit (w.scale*w.scale) (lengthSq w r) := by
  have p := Int.le_of_lt obs.1.1
  have x := evaluateFits obs (horizontal r)
  have z := evaluateFits obs (vertical r)
  exact fitsAdd (enclosedProduct x x p p) (enclosedProduct z z p p)

def Least (e : Evidence) (r : Fin 9) : Prop :=
  ∀ j, j ≠ r → (lengthBand e r).hi < (lengthBand e j).lo

theorem geometryDominates {e : Evidence} {w : World} {r : Fin 9} (obs : Admits e w)
    (least : Least e r) : Dominates w r := by
  intro j h
  have scale := Int.mul_pos obs.1.1 obs.1.1
  have lt := Int.mul_lt_mul_of_pos_right (least j h) scale
  have a := (measuredLength obs r).2
  have b := (measuredLength obs j).1
  exact Int.lt_of_le_of_lt a (Int.lt_of_lt_of_le lt b)

def probe (e : Evidence) (r : Fin 9) (n d : Int) : XY Band :=
  ⟨((e.geom 3).times d).add ((deltaBand e r).x.times n),
   ((e.geom 4).times d).add ((deltaBand e r).z.times n)⟩

theorem pointFits {e : Evidence} {w : World} (obs : Admits e w) (r : Fin 9) (n d : Int) :
    (probe e r n d).x.fit w.scale (pointAt w r n d).x ∧
    (probe e r n d).z.fit w.scale (pointAt w r n d).z :=
  ⟨fitsAdd (fitsTimes (obs.2.1 3)) (fitsTimes (evaluateFits obs (horizontal r))),
   fitsAdd (fitsTimes (obs.2.1 4)) (fitsTimes (evaluateFits obs (vertical r)))⟩

def Interior (e : Evidence) (r : Fin 9) (i : Fin 4) (n d : Int) : Prop :=
  let t := e.tiles i
  let p := probe e r n d
  0 < d ∧ 0 ≤ n ∧ n ≤ d ∧
  t.lx.hi*d < p.x.lo ∧ p.x.hi < t.hx.lo*d ∧
  t.lz.hi*d < p.z.lo ∧ p.z.hi < t.hz.lo*d

instance (e : Evidence) (r : Fin 9) (i : Fin 4) (n d : Int) : Decidable (Interior e r i n d) := by
  unfold Interior
  infer_instance

theorem belowProbe {a b : Band} {scale x p d : Int} (hp : 0 < scale) (hd : 0 < d)
    (ha : a.fit scale x) (hb : b.fit scale p) (condition : a.hi*d < b.lo) : x*d < p := by
  have step := Int.mul_le_mul_of_nonneg_right ha.2 (Int.le_of_lt hd)
  have superior := Int.mul_lt_mul_of_pos_right condition hp
  have mid : a.hi*scale*d < b.lo*scale := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using superior
  exact Int.lt_of_le_of_lt step (Int.lt_of_lt_of_le mid hb.1)

theorem aboveProbe {a b : Band} {scale x p d : Int} (hp : 0 < scale) (hd : 0 < d)
    (ha : a.fit scale x) (hb : b.fit scale p) (condition : b.hi < a.lo*d) : p < x*d := by
  have step := Int.mul_le_mul_of_nonneg_right ha.1 (Int.le_of_lt hd)
  have superior := Int.mul_lt_mul_of_pos_right condition hp
  have mid : b.hi*scale < a.lo*scale*d := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using superior
  exact Int.lt_of_le_of_lt hb.2 (Int.lt_of_lt_of_le mid step)

theorem crossesWith {e : Evidence} {w : World} {r : Fin 9} {i : Fin 4} {n d : Int}
    (obs : Admits e w) (test : Interior e r i n d) : Crosses w r i := by
  rcases test with ⟨pd,pn,nd,mx,Mx,mz,Mz⟩
  rcases obs.2.2 i with ⟨lx,hx,lz,hz⟩
  rcases pointFits obs r n d with ⟨x,z⟩
  exact ⟨n,d,pd,pn,nd,belowProbe obs.1.1 pd lx x mx,aboveProbe obs.1.1 pd hx x Mx,
    belowProbe obs.1.1 pd lz z mz,aboveProbe obs.1.1 pd hz z Mz⟩

def possibleX (t : Tile Band) : Band := ⟨t.lx.lo,t.hx.hi⟩
def possibleZ (t : Tile Band) : Band := ⟨t.lz.lo,t.hz.hi⟩

def separationBand (e : Evidence) (r : Fin 9) (i : Fin 4) : Band :=
  let a := deltaBand e r
  let x := (possibleX (e.tiles i)).sub (e.geom 3)
  let z := (possibleZ (e.tiles i)).sub (e.geom 4)
  (a.x.mul z).sub (a.z.mul x)

def Outside (e : Evidence) (r : Fin 9) (i : Fin 4) : Prop :=
  0 < (separationBand e r i).lo ∨ (separationBand e r i).hi < 0

instance (e : Evidence) (r : Fin 9) (i : Fin 4) : Decidable (Outside e r i) := by
  unfold Outside
  infer_instance

theorem inCandidates {a b : Band} {p s lx hx x : Int}
    (n : 0 < s) (ha : a.fit p lx) (hb : b.fit p hx) (inside : lx*s < x ∧ x < hx*s) :
    (Band.mk a.lo b.hi).fit (p*s) x := by
  have low := Int.mul_le_mul_of_nonneg_right ha.1 (Int.le_of_lt n)
  have high := Int.mul_le_mul_of_nonneg_right hb.2 (Int.le_of_lt n)
  unfold Band.fit
  simp only [← Int.mul_assoc]
  omega

theorem baseAtFits {a : Band} {x p s : Int} (n : 0 < s) (h : a.fit p x) : a.fit (p*s) (x*s) := by
  constructor
  · simpa only [Int.mul_assoc] using Int.mul_le_mul_of_nonneg_right h.1 (Int.le_of_lt n)
  · simpa only [Int.mul_assoc] using Int.mul_le_mul_of_nonneg_right h.2 (Int.le_of_lt n)

theorem pointCollinear (w : World) (r : Fin 9) (n d : Int) :
  (delta w r).x*((pointAt w r n d).z - (w.geom 4)*d) -
    (delta w r).z*((pointAt w r n d).x - (w.geom 3)*d) = 0 := by
  have hx : (pointAt w r n d).x - (w.geom 3)*d = (delta w r).x*n := by
    simp [pointAt] <;> omega
  have hz : (pointAt w r n d).z - (w.geom 4)*d = (delta w r).z*n := by
    simp [pointAt] <;> omega
  rw [hx,hz]
  simp [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]

theorem avoidsWith {e : Evidence} {w : World} {r : Fin 9} {i : Fin 4}
    (obs : Admits e w) (out : Outside e r i) : ¬ Crosses w r i := by
  intro crossing
  rcases crossing with ⟨n,d,pd,_,_,mx,Mx,mz,Mz⟩
  rcases obs.2.2 i with ⟨lx,hx,lz,hz⟩
  have x := inCandidates pd lx hx ⟨mx,Mx⟩
  have z := inCandidates pd lz hz ⟨mz,Mz⟩
  have origX := baseAtFits pd (obs.2.1 3)
  have origZ := baseAtFits pd (obs.2.1 4)
  have s := obs.1.1
  have ps := Int.mul_pos s pd
  have positive := Int.mul_pos s ps
  have vx := evaluateFits obs (horizontal r)
  have vz := evaluateFits obs (vertical r)
  have leftProduct := enclosedProduct vx (fitsSub z origZ) (Int.le_of_lt s) (Int.le_of_lt ps)
  have rightProduct := enclosedProduct vz (fitsSub x origX) (Int.le_of_lt s) (Int.le_of_lt ps)
  have bounds := fitsSub leftProduct rightProduct
  change (separationBand e r i).fit (w.scale*(w.scale*d))
    ((delta w r).x*((pointAt w r n d).z-(w.geom 4)*d) -
      (delta w r).z*((pointAt w r n d).x-(w.geom 3)*d)) at bounds
  rw [pointCollinear] at bounds
  cases out with
  | inl low => have bad := Int.mul_pos low positive
               exact (Int.not_lt.mpr bounds.1) bad
  | inr high => have bad := Int.mul_neg_of_neg_of_pos high positive
                exact (Int.not_lt.mpr bounds.2) bad

theorem optionTrue {e : Evidence} {w : World} {r : Fin 9} {i : Fin 4} {n d : Int}
    (obs : Admits e w) (whole : r = 0 ∨ r = 3 ∨ r = 6) (least : Least e r)
    (test : Interior e r i n d) : answer w i :=
  ⟨r, ⟨obs.1,whole⟩, geometryDominates obs least, crossesWith obs test⟩

theorem optionFalse {e : Evidence} {w : World} {r : Fin 9} {i : Fin 4}
    (obs : Admits e w) (least : Least e r) (test : Outside e r i) : ¬ answer w i := by
  intro res
  rcases res with ⟨j,_,unique,hit⟩
  by_cases jEq : j = r
  · subst j
    exact avoidsWith obs test hit
  · have forward := geometryDominates obs least j jEq
    have reverse := unique r (Ne.symm jEq)
    omega

end PierTape
