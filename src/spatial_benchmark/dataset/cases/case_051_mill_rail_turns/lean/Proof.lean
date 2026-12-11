import Spec

namespace MillRail

set_option maxHeartbeats 5000000

def Gate (e : Evidence) (i : Fin 4) : Prop :=
  let u := e.lanes i
  0 < e.length.lo ∧ 0 ≤ e.radius.lo ∧ e.radius.hi ≤ 16 ∧
  40 < u.acrossX.lo ∧ 40 < u.acrossY.lo ∧ 0 ≤ u.clip.lo ∧
  max (u.acrossX.hi - 40) (u.acrossY.hi - 40) + u.clip.hi < u.arm.lo - 20 ∧
  e.length.hi + u.clip.hi < u.arm.lo - 20

instance (e : Evidence) (i : Fin 4) : Decidable (Gate e i) := by
  unfold Gate
  infer_instance

theorem gateSafe {e : Evidence} {w : World} {i : Fin 4} (seen : Admits e w)
    (gate : Gate e i) : SafeGate w i := by
  obtain ⟨p, length, radius, lanes⟩ := seen
  obtain ⟨x, y, c, m⟩ := lanes i
  rcases gate with ⟨ln,r0,r1,x0,y0,c0,mid,finish⟩
  unfold Band.fit at length radius x y c m
  unfold SafeGate
  dsimp at *
  have ln' := Int.mul_pos ln p
  have r0' := Int.mul_nonneg r0 (Int.le_of_lt p)
  have r1' := Int.mul_le_mul_of_nonneg_right r1 (Int.le_of_lt p)
  have x0' := Int.mul_lt_mul_of_pos_right x0 p
  have y0' := Int.mul_lt_mul_of_pos_right y0 p
  have c0' := Int.mul_nonneg c0 (Int.le_of_lt p)
  have mx := Int.le_max_left ((e.lanes i).acrossX.hi - 40) ((e.lanes i).acrossY.hi - 40)
  have my := Int.le_max_right ((e.lanes i).acrossX.hi - 40) ((e.lanes i).acrossY.hi - 40)
  have midx := Int.mul_lt_mul_of_pos_right (Int.lt_of_le_of_lt (Int.add_le_add_right mx _) mid) p
  have midy := Int.mul_lt_mul_of_pos_right (Int.lt_of_le_of_lt (Int.add_le_add_right my _) mid) p
  have finish' := Int.mul_lt_mul_of_pos_right finish p
  simp only [Int.add_mul, Int.sub_mul] at midx midy finish'
  refine ⟨by omega,by omega,by omega,by omega,by omega,by omega,?_,by omega⟩
  omega

def leaf (e : Evidence) (i : Fin 4) (g : Coeff) : Bool :=
  let u := e.lanes i
  positive g &&
    decide (e.length.hi*coeffDen < total (u.acrossX.lo - 40) (u.acrossY.lo - 40) u.clip.lo g)

theorem lowerWorld {e : Evidence} {w : World} {i : Fin 4} {g : Coeff}
    (seen : Admits e w) (h : leaf e i g = true) :
    w.length*coeffDen < total ((w.lanes i).acrossX-40*w.scale)
      ((w.lanes i).acrossY-40*w.scale) (w.lanes i).clip g := by
  have hx := (seen.2.2.2 i).1.1
  have hy := (seen.2.2.2 i).2.1.1
  have hc := (seen.2.2.2 i).2.2.1.1
  have len := seen.2.1.2
  simp only [leaf, Bool.and_eq_true, positive, decide_eq_true_eq] at h
  obtain ⟨⟨_,gx,gy,gc⟩, lower⟩ := h
  have x' : ((e.lanes i).acrossX.lo - 40)*w.scale ≤ ((w.lanes i).acrossX-40*w.scale) := by
    simp only [Int.sub_mul]
    all_goals omega
  have y' : ((e.lanes i).acrossY.lo - 40)*w.scale ≤ ((w.lanes i).acrossY-40*w.scale) := by
    simp only [Int.sub_mul]
    all_goals omega
  have l := Int.mul_le_mul_of_nonneg_right len (by decide : 0 ≤ coeffDen)
  have x := Int.mul_le_mul_of_nonneg_right x' gx
  have y := Int.mul_le_mul_of_nonneg_right y' gy
  have c := Int.mul_le_mul_of_nonneg_right hc gc
  have k := Int.mul_lt_mul_of_pos_right lower seen.1
  simp only [total, Int.add_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at *
  omega

theorem lowerPose {e : Evidence} {w : World} {i : Fin 4} {g p : Coeff}
    (seen : Admits e w) (h : leaf e i g = true) (safe : SafeGate w i)
    (pIn : InCell g p) :
    w.length * p.den < total ((w.lanes i).acrossX - 40*w.scale)
      ((w.lanes i).acrossY - 40*w.scale) (w.lanes i).clip p := by
  have bound := lowerWorld seen h
  rcases pIn with ⟨dp,hx,hy,hc⟩
  have x := Int.mul_le_mul_of_nonneg_left hx (Int.le_of_lt safe.2.2.2.1)
  have y := Int.mul_le_mul_of_nonneg_left hy (Int.le_of_lt safe.2.2.2.2.1)
  have c := Int.mul_le_mul_of_nonneg_left hc safe.2.2.2.2.2.1
  have compare := Int.mul_lt_mul_of_pos_right bound dp
  have out : (w.length * p.den)*coeffDen <
      (total ((w.lanes i).acrossX - 40*w.scale)
      ((w.lanes i).acrossY - 40*w.scale) (w.lanes i).clip p)*coeffDen := by
    simp only [total, Int.add_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at *
    all_goals omega
  unfold coeffDen at out
  omega

theorem sourcePass {e : Evidence} {w : World} {i : Fin 4} {cells : List Coeff}
    (seen : Admits e w) (gate : Gate e i) (sweep : cells.all (leaf e i) = true) :
    ClockwiseSweep cells w i := by
  have safe := gateSafe seen gate
  refine ⟨safe,?_⟩
  intro g gIn p h
  have ok := List.all_eq_true.mp sweep g gIn
  exact lowerPose seen ok safe h

def Block (e : Evidence) (i : Fin 4) (n d : Int) : Prop :=
  let u := e.lanes i
  let f := direction n d
  0 < n ∧ n < d ∧ 0 < f.den ∧ 0 ≤ f.x ∧ 0 ≤ f.y ∧ 0 ≤ f.cut ∧
  total u.acrossX.hi u.acrossY.hi u.clip.hi f < e.length.lo*f.den ∧
  (u.acrossX.hi + u.clip.hi)*283 < e.length.lo*200 ∧
  u.acrossY.hi*283 < e.length.lo*200

instance (e : Evidence) (i : Fin 4) (n d : Int) : Decidable (Block e i n d) := by
  unfold Block
  infer_instance

theorem sourceBlock {e : Evidence} {w : World} {i : Fin 4} {n d : Int}
    (seen : Admits e w) (h : Block e i n d) : BothSensesBlocked w i := by
  rcases h with ⟨np, nd, dp, fx,fy,fc,blocked,rx,ry⟩
  obtain ⟨xp, yp, cp, _⟩ := seen.2.2.2 i
  have lp := seen.2.1.1
  have lx := Int.mul_le_mul_of_nonneg_right xp.2 fx
  have ly := Int.mul_le_mul_of_nonneg_right yp.2 fy
  have lc := Int.mul_le_mul_of_nonneg_right cp.2 fc
  have ld := Int.mul_le_mul_of_nonneg_right lp (Int.le_of_lt dp)
  have bd := Int.mul_lt_mul_of_pos_right blocked seen.1
  have xr := Int.mul_lt_mul_of_pos_right rx seen.1
  have yr := Int.mul_lt_mul_of_pos_right ry seen.1
  have xrs := Int.mul_le_mul_of_nonneg_right xp.2 (by decide : 0 ≤ (283 : Int))
  have yrs := Int.mul_le_mul_of_nonneg_right yp.2 (by decide : 0 ≤ (283 : Int))
  have crs := Int.mul_le_mul_of_nonneg_right cp.2 (by decide : 0 ≤ (283 : Int))
  have lenr := Int.mul_le_mul_of_nonneg_right lp (by decide : 0 ≤ (200 : Int))
  unfold BothSensesBlocked ReverseBlocked
  refine ⟨⟨n,d,np,nd,dp,?_⟩,?_⟩
  · simp only [total, Int.add_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at *
    all_goals omega
  · constructor <;> simp only [Int.add_mul, Int.mul_add, Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] at *
    all_goals omega

theorem positiveDiagonalFactor : 2 * (200 : Int)^2 < 283^2 := by decide


-- A one-angle swept test can pass even while both arcs contain blockers.
def AtDiagonal (w : World) (i : Fin 4) : Prop :=
  let u := w.lanes i
  let a := u.acrossX + u.acrossY + u.clip - 80*w.scale
  0 ≤ a ∧ 0 < w.length ∧ w.length * w.length < 2*(a*a)

def DiagonalGuard (e : Evidence) (i : Fin 4) : Prop :=
  let u := e.lanes i
  let a := u.acrossX.lo + u.acrossY.lo + u.clip.lo - 80
  0 ≤ a ∧ 0 < e.length.lo ∧
  e.length.hi * e.length.hi < 2*(a*a)

instance (e : Evidence) (i : Fin 4) : Decidable (DiagonalGuard e i) := by
  unfold DiagonalGuard
  infer_instance

theorem sqMono {a b : Int} (pos : 0 ≤ a) (le : a ≤ b) : a*a ≤ b*b := by
  have pb := Int.le_trans pos le
  exact Int.le_trans (Int.mul_le_mul_of_nonneg_right le pos)
    (Int.mul_le_mul_of_nonneg_left le pb)

theorem diagonalAt {e : Evidence} {w : World} {i : Fin 4}
    (seen : Admits e w) (h : DiagonalGuard e i) : AtDiagonal w i := by
  let a := (e.lanes i).acrossX.lo + (e.lanes i).acrossY.lo + (e.lanes i).clip.lo - 80
  let b := (w.lanes i).acrossX + (w.lanes i).acrossY + (w.lanes i).clip - 80*w.scale
  change 0 ≤ a ∧ 0 < e.length.lo ∧ e.length.hi * e.length.hi < 2*(a*a) at h
  change 0 ≤ b ∧ 0 < w.length ∧ w.length * w.length < 2*(b*b)
  have ba : a*w.scale ≤ b := by
    have x := (seen.2.2.2 i).1.1
    have y := (seen.2.2.2 i).2.1.1
    have c := (seen.2.2.2 i).2.2.1.1
    dsimp [a,b]
    simp only [Int.add_mul, Int.sub_mul]
    omega
  have ap := Int.mul_nonneg h.1 (Int.le_of_lt seen.1)
  have bp := Int.le_trans ap ba
  have lp := Int.lt_of_lt_of_le (Int.mul_pos h.2.1 seen.1) seen.2.1.1
  have ls := sqMono (Int.le_of_lt lp) seen.2.1.2
  have bs := sqMono ap ba
  have twice := Int.mul_le_mul_of_nonneg_left bs (by decide : (0 : Int) ≤ 2)
  have lifted := Int.mul_lt_mul_of_pos_right h.2.2 (Int.mul_pos seen.1 seen.1)
  have middle : (e.length.hi*w.scale)*(e.length.hi*w.scale) <
      2*((a*w.scale)*(a*w.scale)) := by
    simpa only [Int.mul_assoc, Int.mul_left_comm, Int.mul_comm] using lifted
  exact ⟨bp, lp, Int.lt_of_le_of_lt ls (Int.lt_of_lt_of_le middle twice)⟩

end MillRail
