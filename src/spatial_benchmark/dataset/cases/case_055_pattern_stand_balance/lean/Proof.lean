import Spec

namespace PatternBalance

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


def exactBand (n : Int) : Band := ⟨n,n⟩

theorem fitsExact (s n : Int) : (exactBand n).fit s (n*s) := by
  simp [exactBand, Band.fit]

def areaBand (p : Prism Band) : Band := (p.hx.sub p.lx).mul (p.hy.sub p.ly)

def volumeBand (p : Prism Band) : Band := (areaBand p).mul p.depth

theorem areaFit {e : Prism Band} {w : Prism Int} {s : Int} (sp : 0 ≤ s) (h : e.fit w s) :
    (areaBand e).fit (s*s) w.area := by
  obtain ⟨lx,hx,ly,hy,_⟩ := h
  exact enclosedProduct (fitsSub hx lx) (fitsSub hy ly) sp sp

theorem volumeFit {e : Prism Band} {w : Prism Int} {s : Int} (sp : 0 ≤ s) (h : e.fit w s) :
    (volumeBand e).fit (s*s*s) w.volume :=
  enclosedProduct (areaFit sp h) h.2.2.2.2 (Int.mul_nonneg sp sp) sp

def totalVolumeBand (e : Layout Band) : Band :=
  ((volumeBand e.outer).sub ((volumeBand e.jade).sub (volumeBand e.inset))).sub (volumeBand e.amber)

theorem totalVolumeFit {e : Layout Band} {w : World} (h : Admits e w) :
    (totalVolumeBand e).fit (w.scale*w.scale*w.scale) (volume w) := by
  have p := Int.le_of_lt h.1
  exact fitsSub
    (fitsSub (volumeFit p h.2.1) (fitsSub (volumeFit p h.2.2.1) (volumeFit p h.2.2.2.1)))
    (volumeFit p h.2.2.2.2.1)

theorem volumePositive {e : Layout Band} {w : World} (h : Admits e w)
    (p : 0 < (totalVolumeBand e).lo) : 0 < volume w :=
  Int.lt_of_lt_of_le (Int.mul_pos p (Int.mul_pos (Int.mul_pos h.1 h.1) h.1))
    (totalVolumeFit h).1

def Prism.projected (p : Prism Int) (s nx ny offset zPair plumb : Int) : Int :=
  p.volume*(((p.hx+p.lx)*nx + (p.hy+p.ly)*ny - offset*s)*tiltUnit*s - nx*plumb*zPair)

def projectedBand (p : Prism Band) (plumb zPair : Band) (nx ny offset : Int) : Band :=
  let face := (((p.hx.add p.lx).times nx).add ((p.hy.add p.ly).times ny)).sub (exactBand offset)
  let off := ((plumb.mul zPair).times nx)
  (volumeBand p).mul ((face.times tiltUnit).sub off)

theorem projectedFit {e : Prism Band} {w : Prism Int} {s : Int}
    (p : 0 ≤ s) (h : e.fit w s) (nx ny offset : Int)
    {zPair slope : Band} {z sl : Int} (hz : zPair.fit s z) (hs : slope.fit s sl) :
    (projectedBand e slope zPair nx ny offset).fit (s*s*s*(s*s)) (w.projected s nx ny offset z sl) := by
  have face := fitsSub
    (fitsAdd (fitsTimes (c:=nx) (fitsAdd h.2.1 h.1)) (fitsTimes (c:=ny) (fitsAdd h.2.2.2.1 h.2.2.1)))
    (fitsExact s offset)
  have scaled := fitsTimes (c:=tiltUnit) face
  have raised :
      (((((e.hx.add e.lx).times nx).add ((e.hy.add e.ly).times ny)).sub (exactBand offset)).times tiltUnit).fit (s*s)
        (((w.hx+w.lx)*nx + (w.hy+w.ly)*ny - offset*s)*tiltUnit*s) := by
    unfold Band.fit at scaled ⊢
    exact ⟨by simpa only [Int.mul_assoc] using Int.mul_le_mul_of_nonneg_right scaled.1 p,
      by simpa only [Int.mul_assoc] using Int.mul_le_mul_of_nonneg_right scaled.2 p⟩
  have off := fitsTimes (c:=nx) (enclosedProduct hs hz p p)
  have content := fitsSub raised off
  unfold projectedBand Prism.projected
  simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using
    enclosedProduct (volumeFit p h) content (Int.mul_nonneg (Int.mul_nonneg p p) p) (Int.mul_nonneg p p)

def projection (w : World) (nx ny offset : Int) : Int :=
  let b := w.body
  let h := b.outer.depth
  let f := fun (p : Prism Int) (z : Int) => p.projected w.scale nx ny offset z b.plumb
  f b.outer h - (f b.jade (2*h-b.jade.depth) - f b.inset (2*h-b.inset.depth)) -
    f b.amber (2*h-b.amber.depth)

def projectionBand (e : Layout Band) (nx ny offset : Int) : Band :=
  let h := e.outer.depth
  let d := fun (p : Prism Band) => (h.times 2).sub p.depth
  let f := fun (p : Prism Band) (z : Band) => projectedBand p e.plumb z nx ny offset
  ((f e.outer h).sub ((f e.jade (d e.jade)).sub (f e.inset (d e.inset)))).sub (f e.amber (d e.amber))

theorem projectionFit {e : Layout Band} {w : World} (h : Admits e w) (nx ny offset : Int) :
    (projectionBand e nx ny offset).fit (w.scale*w.scale*w.scale*(w.scale*w.scale)) (projection w nx ny offset) := by
  obtain ⟨pos, outer, jade, inset, amber, _, tilted⟩ := h
  have p := Int.le_of_lt pos
  have frame := outer.2.2.2.2
  have twice := fitsTimes (c := 2) frame
  apply fitsSub (fitsSub
    (projectedFit p outer nx ny offset frame tilted)
    (fitsSub
      (projectedFit p jade nx ny offset (by simpa [Int.mul_comm] using fitsSub twice jade.2.2.2.2) tilted)
      (projectedFit p inset nx ny offset (by simpa [Int.mul_comm] using fitsSub twice inset.2.2.2.2) tilted)))
  exact projectedFit p amber nx ny offset (by simpa [Int.mul_comm] using fitsSub twice amber.2.2.2.2) tilted

def Point.scaled (u : Point Int) (s : Int) : Point Int := ⟨u.x*s,u.y*s⟩

def cornerBand (e : Layout Band) (u v : Point Int) : Band :=
  projectionBand e (u.y-v.y) (v.x-u.x) (2*((u.y-v.y)*u.x+(v.x-u.x)*u.y))

def weighted (s sl nx ny offset x y z v : Int) : Int :=
  (tiltUnit*s*x - sl*z)*nx + tiltUnit*s*y*ny - offset*s*(tiltUnit*s*v)

theorem weightedSub (s sl nx ny offset x₁ y₁ z₁ v₁ x₂ y₂ z₂ v₂ : Int) :
    weighted s sl nx ny offset (x₁-x₂) (y₁-y₂) (z₁-z₂) (v₁-v₂) =
      weighted s sl nx ny offset x₁ y₁ z₁ v₁ - weighted s sl nx ny offset x₂ y₂ z₂ v₂ := by
  simp only [weighted, Int.mul_sub, Int.sub_mul]
  omega

theorem Prism.weightedEq (p : Prism Int) (s nx ny offset z sl : Int) :
    p.projected s nx ny offset z sl = weighted s sl nx ny offset p.firstX p.firstY (p.firstZ z) p.volume := by
  simp only [Prism.projected, weighted, Prism.firstX, Prism.firstY, Prism.firstZ,
    Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega

theorem projectionLinear (w : World) (nx ny offset : Int) :
    projection w nx ny offset = plumbX w*nx + plumbY w*ny - offset*w.scale*plumbMass w := by
  simp only [projection, Prism.weightedEq, ← weightedSub]
  rfl

theorem edgeCorner (w : World) (u v : Point Int) :
    edge w (u.scaled w.scale) (v.scaled w.scale) =
      w.scale*projection w (u.y-v.y) (v.x-u.x) (2*((u.y-v.y)*u.x+(v.x-u.x)*u.y)) := by
  rw [projectionLinear]
  simp only [edge, Point.scaled, Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul,
    Int.mul_assoc, Int.mul_left_comm, Int.mul_comm]
  omega


def clear (sgn : Bool) (b : Band) : Bool := if sgn then decide (0 < b.lo) else decide (b.hi < 0)

theorem cornerPositive {e : Layout Band} {w : World} {u v : Point Int} {sgn : Bool}
    (h : Admits e w) (det : clear sgn (cornerBand e u v) = true) :
    0 < polarity sgn * edge w (u.scaled w.scale) (v.scaled w.scale) := by
  have p := projectionFit h (u.y-v.y) (v.x-u.x) (2*((u.y-v.y)*u.x+(v.x-u.x)*u.y))
  have s := Int.mul_pos (Int.mul_pos (Int.mul_pos h.1 h.1) h.1) (Int.mul_pos h.1 h.1)
  rw [edgeCorner]
  cases sgn
  · have t : (cornerBand e u v).hi < 0 := by simpa [clear] using det
    have bound := Int.mul_neg_of_neg_of_pos t s
    have negative := Int.lt_of_le_of_lt p.2 bound
    have verified := Int.mul_neg_of_pos_of_neg h.1 negative
    simpa [polarity] using Int.neg_pos_of_neg verified
  · have t : 0 < (cornerBand e u v).lo := by simpa [clear] using det
    have bound := Int.mul_pos t s
    have pos := Int.lt_of_lt_of_le bound p.1
    simpa [polarity] using Int.mul_pos h.1 pos

def select (b : Band) (hi : Bool) : Int := if hi then b.hi else b.lo
def pointCorner (b : Point Band) (hiX hiY : Bool) : Point Int :=
  ⟨select b.x hiX,select b.y hiY⟩

def corners (b : Point Band) : List (Point Int) :=
  [pointCorner b false false,pointCorner b false true,pointCorner b true false,pointCorner b true true]

theorem cornerListed (b : Point Band) (hx hy : Bool) : pointCorner b hx hy ∈ corners b := by
  cases hx <;> cases hy <;> simp [corners]

def works (e : Layout Band) (sgn : Bool) (a b : Point Band) : Bool :=
  (corners a).all fun u => (corners b).all fun v => clear sgn (cornerBand e u v)

theorem intervalPositive {b : Band} {s t : Int} {f : Int → Int} (h : b.fit s t)
    (affine : ∃ k c, ∀ x, f x = k*x+c)
    (lo : 0 < f (b.lo*s)) (hi : 0 < f (b.hi*s)) : 0 < f t := by
  rcases affine with ⟨k,c,a⟩
  rw [a] at lo hi ⊢
  by_cases kpos : 0 ≤ k
  · have step := Int.mul_le_mul_of_nonneg_left h.1 kpos
    omega
  · have step := Int.mul_le_mul_of_nonpos_left (by omega : k ≤ 0) h.2
    omega

theorem affineAx (sgn : Bool) (w : World) (y : Int) (v : Point Int) :
    ∃ k c, ∀ x, polarity sgn * edge w ⟨x,y⟩ v = k*x+c := by
  refine ⟨polarity sgn*(-plumbY w + (2*plumbMass w)*v.y),polarity sgn*edge w ⟨0,y⟩ v,?_⟩
  intro x
  simp only [edge, Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul, Int.neg_mul, Int.mul_neg,
    Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, Int.mul_zero, Int.zero_mul]
  omega

theorem affineAy (sgn : Bool) (w : World) (x : Int) (v : Point Int) :
    ∃ k c, ∀ y, polarity sgn * edge w ⟨x,y⟩ v = k*y+c := by
  refine ⟨polarity sgn*(plumbX w-(2*plumbMass w)*v.x),polarity sgn*edge w ⟨x,0⟩ v,?_⟩
  intro y
  simp only [edge, Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul,
    Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, Int.mul_zero, Int.zero_mul]
  omega

theorem affineBx (sgn : Bool) (w : World) (u : Point Int) (y : Int) :
    ∃ k c, ∀ x, polarity sgn * edge w u ⟨x,y⟩ = k*x+c := by
  refine ⟨polarity sgn*(plumbY w-(2*plumbMass w)*u.y),polarity sgn*edge w u ⟨0,y⟩,?_⟩
  intro x
  simp only [edge, Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul,
    Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, Int.mul_zero, Int.zero_mul]
  omega

theorem affineBy (sgn : Bool) (w : World) (u : Point Int) (x : Int) :
    ∃ k c, ∀ y, polarity sgn * edge w u ⟨x,y⟩ = k*y+c := by
  refine ⟨polarity sgn*(-plumbX w+(2*plumbMass w)*u.x),polarity sgn*edge w u ⟨x,0⟩,?_⟩
  intro y
  simp only [edge, Int.mul_add, Int.mul_sub, Int.add_mul, Int.sub_mul, Int.neg_mul, Int.mul_neg,
    Int.mul_assoc, Int.mul_left_comm, Int.mul_comm, Int.mul_zero, Int.zero_mul]
  omega

theorem measuredEdge {e : Layout Band} {w : World} {u v : Point Int}
    {a b : Point Band} {sgn : Bool} (h : Admits e w)
    (au : a.fit u w.scale) (bv : b.fit v w.scale) (done : works e sgn a b = true) :
    0 < polarity sgn * edge w u v := by
  let p := polarity sgn
  let z := w.scale
  have c (ax ay bx bY : Bool) :
      0 < p * edge w ⟨select a.x ax*z,select a.y ay*z⟩ ⟨select b.x bx*z,select b.y bY*z⟩ := by
    have one := List.all_eq_true.mp done _ (cornerListed a ax ay)
    have two := List.all_eq_true.mp one _ (cornerListed b bx bY)
    exact cornerPositive h two
  have c1 (ay bx bY : Bool) :
      0 < p * edge w ⟨u.x,select a.y ay*z⟩ ⟨select b.x bx*z,select b.y bY*z⟩ :=
    intervalPositive (f:=fun x => p * edge w ⟨x,select a.y ay*z⟩ ⟨select b.x bx*z,select b.y bY*z⟩)
      au.1 (affineAx sgn w _ _) (c false ay bx bY) (c true ay bx bY)
  have c2 (bx bY : Bool) :
      0 < p * edge w u ⟨select b.x bx*z,select b.y bY*z⟩ :=
    intervalPositive (f:=fun y => p * edge w ⟨u.x,y⟩ ⟨select b.x bx*z,select b.y bY*z⟩)
      au.2 (affineAy sgn w _ _) (c1 false bx bY) (c1 true bx bY)
  have c3 (bY : Bool) :
      0 < p * edge w u ⟨v.x,select b.y bY*z⟩ :=
    intervalPositive (f:=fun x => p * edge w u ⟨x,select b.y bY*z⟩)
      bv.1 (affineBx sgn w _ _) (c2 false bY) (c2 true bY)
  exact intervalPositive (f:=fun y => p * edge w u ⟨v.x,y⟩)
    bv.2 (affineBy sgn w _ _) (c3 false) (c3 true)

def standPass (e : Layout Band) (i : Fin 4) : Prop :=
  let t := e.stands i
  0 < (totalVolumeBand e).lo ∧
  works e true t.a t.b = true ∧ works e true t.b t.c = true ∧ works e true t.c t.a = true

instance (e : Layout Band) (i : Fin 4) : Decidable (standPass e i) := by
  unfold standPass
  infer_instance

theorem certifiedPass {e : Layout Band} {w : World} {i : Fin 4}
    (h : Admits e w) (tested : standPass e i) : stable w i := by
  rcases tested with ⟨body,ab,bc,ca⟩
  obtain ⟨a,b,c⟩ := h.2.2.2.2.2.1 i
  exact ⟨volumePositive h body,
    by simpa [polarity] using measuredEdge h a b ab,
    by simpa [polarity] using measuredEdge h b c bc,
    by simpa [polarity] using measuredEdge h c a ca⟩

def standFail (e : Layout Band) (i : Fin 4) : Prop :=
  let t := e.stands i
  works e false t.a t.b = true ∨ works e false t.b t.c = true ∨ works e false t.c t.a = true

instance (e : Layout Band) (i : Fin 4) : Decidable (standFail e i) := by
  unfold standFail
  infer_instance

theorem certifiedFail {e : Layout Band} {w : World} {i : Fin 4}
    (h : Admits e w) (tested : standFail e i) : ¬ stable w i := by
  intro res
  obtain ⟨a,b,c⟩ := h.2.2.2.2.2.1 i
  rcases tested with ab|bc|ca
  · have x := measuredEdge h a b ab
    simp [polarity] at x
    exact (Int.not_lt.mpr (Int.le_of_lt x)) res.2.1
  · have x := measuredEdge h b c bc
    simp [polarity] at x
    exact (Int.not_lt.mpr (Int.le_of_lt x)) res.2.2.1
  · have x := measuredEdge h c a ca
    simp [polarity] at x
    exact (Int.not_lt.mpr (Int.le_of_lt x)) res.2.2.2

end PatternBalance
