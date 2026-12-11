import Spec

namespace ArcTrolley

private theorem bandAdd {a b : Band} {s x y : Int}
    (hx : a.contains s x) (hy : b.contains s y) :
    (a.add b).contains s (x + y) := by
  unfold Band.contains Band.add at *
  simp only [Int.add_mul]
  omega

private theorem bandSub {a b : Band} {s x y : Int}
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

private theorem bandMul {a b : Band} {s t x y : Int}
    (hs : 0 ≤ s) (ht : 0 ≤ t) (hx : a.contains s x) (hy : b.contains t y) :
    (a.mul b).contains (s * t) (x * y) := by
  unfold Band.contains Band.mul at *
  have hst := Int.mul_nonneg hs ht
  simp only [minOfScaled _ _ _ hst, maxOfScaled _ _ _ hst, reassociate]
  exact corners hx hy

private theorem powOne (x : Int) : x ^ 1 = x := by
  rw [show (1 : Nat) = 0 + 1 by decide, Int.pow_succ, Int.pow_zero, Int.one_mul]

private theorem powAdd (x : Int) (n m : Nat) : x ^ (n + m) = x ^ n * x ^ m := by
  induction m with
  | zero => simp
  | succ m ih => rw [Nat.add_succ, Int.pow_succ, Int.pow_succ, ih, Int.mul_assoc]

theorem boundSound {α : Type} {bands : α → Band} {values : α → Int} {u : Int}
    (hu : 0 ≤ u) (h : ∀ a, (bands a).contains u (values a)) (expr : Expr α n) :
    (expr.bound bands).contains (u ^ n) (expr.eval values u) := by
  induction expr with
  | var a => simpa [Expr.bound, Expr.eval, powOne] using h a
  | const a =>
    simp only [Expr.bound, Expr.eval, Band.contains, powOne]
    exact ⟨Int.le_refl _, Int.le_refl _⟩
  | add a b ha hb => exact bandAdd ha hb
  | sub a b ha hb => exact bandSub ha hb
  | @mul n m a b ha hb =>
    simp only [Expr.bound, Expr.eval, powAdd]
    exact bandMul (Int.pow_nonneg hu) (Int.pow_nonneg hu) ha hb

theorem strictlyPositive {α : Type} {bands : α → Band} {values : α → Int} {u : Int}
    (hu : 0 < u) (h : ∀ a, (bands a).contains u (values a)) (expr : Expr α n)
    (hs : 0 < (expr.bound bands).lo) : 0 < expr.eval values u := by
  have value := (boundSound (Int.le_of_lt hu) h expr).1
  have pos := Int.mul_pos hs (Int.pow_pos (m := n) hu)
  exact Int.lt_of_lt_of_le pos value

theorem strictlyNegative {α : Type} {bands : α → Band} {values : α → Int} {u : Int}
    (hu : 0 < u) (h : ∀ a, (bands a).contains u (values a)) (expr : Expr α n)
    (hs : (expr.bound bands).hi < 0) : expr.eval values u < 0 := by
  have value := (boundSound (Int.le_of_lt hu) h expr).2
  have neg := Int.mul_neg_of_neg_of_pos hs (Int.pow_pos (m := n) hu)
  exact Int.lt_of_le_of_lt value neg

def centerWithin (e : Expr Global 2) (bounds : Band) (b : Source) : Prop :=
  0 < ((Expr.sub e (.mul (.const bounds.lo) denom)).bound b.globals).lo ∧
  ((Expr.sub e (.mul (.const bounds.hi) denom)).bound b.globals).hi < 0

instance (e : Expr Global 2) (bounds : Band) (b : Source) :
    Decidable (centerWithin e bounds b) := by unfold centerWithin; infer_instance

theorem allCenter {w : World} {b : Source} (hw : w.satisfies b)
    (e : Expr Global 2) (bounds : Band) (hb : centerWithin e bounds b) :
    bounds.contains (w.scale * w.d) (e.eval w.globals w.scale) := by
  have low := strictlyPositive hw.1 hw.2.1 (Expr.sub e (.mul (.const bounds.lo) denom)) hb.1
  have high := strictlyNegative hw.1 hw.2.1 (Expr.sub e (.mul (.const bounds.hi) denom)) hb.2
  unfold Band.contains
  change 0 < e.eval w.globals w.scale - (bounds.lo * w.scale) * w.d at low
  change e.eval w.globals w.scale - (bounds.hi * w.scale) * w.d < 0 at high
  simp only [Int.mul_assoc] at low high
  omega

def yCut (value : Int) : Expr Global 2 :=
  .sub (.mul (.var .tealSlope) (.sub (.var .rustOffset) (.const value)))
       (.mul (.var .rustSlope) (.sub (.var .tealOffset) (.const value)))

def yWithin (bounds : Band) (b : Source) : Prop :=
  0 < ((yCut bounds.lo).bound b.globals).lo ∧
  ((yCut bounds.hi).bound b.globals).hi < 0

instance (bounds : Band) (b : Source) : Decidable (yWithin bounds b) := by
  unfold yWithin
  infer_instance

private theorem yCutEval (w : World) (value : Int) :
    (yCut value).eval w.globals w.scale =
      w.cy - (value * w.scale) * w.d := by
  simp only [yCut, World.cy, World.d, centerYNum, denom, Expr.eval, Int.mul_sub,
    Int.sub_mul, Int.mul_assoc, Int.mul_comm, Int.mul_left_comm]
  omega

theorem allCenterY {w : World} {b : Source} (hw : w.satisfies b)
    (bounds : Band) (hb : yWithin bounds b) :
    bounds.contains (w.scale * w.d) w.cy := by
  have low := strictlyPositive hw.1 hw.2.1 (yCut bounds.lo) hb.1
  have high := strictlyNegative hw.1 hw.2.1 (yCut bounds.hi) hb.2
  rw [yCutEval w bounds.lo] at low
  rw [yCutEval w bounds.hi] at high
  unfold Band.contains
  simp only [Int.mul_assoc] at low high
  omega

def localBands (b : Source) (j : Fin 4) (xb yb : Band) : Local → Band
  | .px => b.pair j .px
  | .py => b.pair j .py
  | .qx => b.pair j .qx
  | .qy => b.pair j .qy
  | .cx => xb
  | .cy => yb

theorem allLocals {w : World} {b : Source} (hw : w.satisfies b) (hd : 0 < w.d)
    (j : Fin 4) (xb yb : Band)
    (hx : centerWithin centerXNum xb b) (hy : yWithin yb b) :
    ∀ i, (localBands b j xb yb i).contains (w.scale * w.d) (w.local j i) := by
  have lift : ∀ i, (b.pair j i).contains (w.scale * w.d) (w.pair j i * w.d) := by
    intro i
    rcases hw.2.2 j i with ⟨l, r⟩
    unfold Band.contains
    rw [← Int.mul_assoc, ← Int.mul_assoc]
    exact ⟨Int.mul_le_mul_of_nonneg_right l (Int.le_of_lt hd),
      Int.mul_le_mul_of_nonneg_right r (Int.le_of_lt hd)⟩
  intro i
  cases i with
  | px => exact lift .px
  | py => exact lift .py
  | qx => exact lift .qx
  | qy => exact lift .qy
  | cx => exact allCenter hw centerXNum xb hx
  | cy => exact allCenterY hw yb hy

structure Guard where
  x : Band
  y : Band

def Guard.works (g : Guard) (b : Source) : Prop :=
  0 < (denom.bound b.globals).lo ∧
  0 < (southOfHandle.bound b.globals).lo ∧
  0 < (westGuard.bound b.globals).lo ∧
  centerWithin centerXNum g.x b ∧ yWithin g.y b

instance (g : Guard) (b : Source) : Decidable (g.works b) := by
  unfold Guard.works
  infer_instance

theorem guardValid {w : World} {b : Source} {g : Guard} (hw : w.satisfies b)
    (hg : g.works b) : w.valid ∧ w.west := by
  have d := strictlyPositive hw.1 hw.2.1 denom hg.1
  have s := strictlyPositive hw.1 hw.2.1 southOfHandle hg.2.1
  have h := strictlyPositive hw.1 hw.2.1 westGuard hg.2.2.1
  exact ⟨⟨hw.1, Int.ne_of_gt d, s, Int.ne_of_gt h⟩, Int.mul_pos h d⟩

theorem positiveOption {w : World} {b : Source} {g : Guard} (hw : w.satisfies b)
    (hg : g.works b) (j : Fin 4) (hp : 0 < (approach.bound (localBands b j g.x g.y)).lo) :
    w.closes j := by
  have hd := strictlyPositive hw.1 hw.2.1 denom hg.1
  have hp' := strictlyPositive (Int.mul_pos hw.1 hd)
    (allLocals hw hd j g.x g.y hg.2.2.2.1 hg.2.2.2.2) approach hp
  exact Or.inl ⟨(guardValid hw hg).2, hp'⟩

theorem negativeOption {w : World} {b : Source} {g : Guard} (hw : w.satisfies b)
    (hg : g.works b) (j : Fin 4) (hn : (approach.bound (localBands b j g.x g.y)).hi < 0) :
    ¬w.closes j := by
  have hd := strictlyPositive hw.1 hw.2.1 denom hg.1
  have hn' := strictlyNegative (Int.mul_pos hw.1 hd)
    (allLocals hw hd j g.x g.y hg.2.2.2.1 hg.2.2.2.2) approach hn
  rintro (⟨_, h⟩ | ⟨h, _⟩)
  · exact (Int.not_lt.mpr (Int.le_of_lt hn')).elim h
  · exact h (guardValid hw hg).2

/-- Each axle line contains the derived homogeneous center. -/
theorem centerOnAxles (w : World) :
    let unit := 1000 * w.scale
    let a := w.globals .tealOffset
    let b := w.globals .rustOffset
    let s := w.globals .tealSlope
    let t := w.globals .rustSlope
    unit * w.cy = s * w.cx + unit * a * w.d ∧
    unit * w.cy = t * w.cx + unit * b * w.d := by
  dsimp [World.cy, World.cx, World.d, centerXNum, centerYNum, denom, Expr.eval]
  simp only [Int.mul_sub, Int.sub_mul, Int.mul_assoc,
    Int.mul_comm, Int.mul_left_comm]
  omega

theorem handleMovesSouth {w : World} (h : w.valid) : w.handleMotionY < 0 := by
  have nonzero := Int.mul_ne_zero h.2.2.2 h.2.1
  by_cases hz : w.west
  · have positive : 0 < westGuard.eval w.globals w.scale * w.d := hz
    simp [World.handleMotionY, World.spin, hz]
    omega
  · have nonpos : westGuard.eval w.globals w.scale * w.d ≤ 0 := Int.le_of_not_gt hz
    simp [World.handleMotionY, World.spin, hz]
    omega

private theorem derivativeIdentity (w : World) (j : Fin 4) :
    w.gapDerivative j = -2 * w.spin * approach.eval (w.local j) (w.scale * w.d) := by
  simp only [World.gapDerivative, approach, Expr.eval, Int.mul_sub, Int.sub_mul,
    Int.mul_add, Int.add_mul, Int.neg_mul, Int.mul_neg, Int.mul_assoc,
    Int.mul_comm, Int.mul_left_comm]
  omega

theorem optionMeansNegativeDerivative (w : World) (j : Fin 4) :
    w.closes j ↔ w.gapDerivative j < 0 := by
  rw [derivativeIdentity]
  by_cases h : w.west <;> simp [World.closes, World.spin, h] <;> omega

end ArcTrolley
