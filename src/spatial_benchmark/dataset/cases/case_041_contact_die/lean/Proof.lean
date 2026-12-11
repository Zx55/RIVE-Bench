import Spec

namespace ContactDie

theorem forcedFits {c : Chart} {prev here : Cell} {track : List Cell}
    (h : Forced c prev here track) : Follow c prev here track := by
  induction track generalizing prev here with
  | nil =>
    change here = 15 at h
    subst here
    exact Follow.dock _
  | cons next rest ih =>
    have x := h
    change here ≠ 15 ∧ neighbors c prev here = [next] ∧ Forced c here next rest at x
    apply Follow.tip x.1
    · rw [x.2.1]
      simp
    · exact ih x.2.2

theorem forcedUnique {c : Chart} {prev here : Cell} {known actual : List Cell}
    (h : Forced c prev here known) (legal : Follow c prev here actual) : actual = known := by
  induction legal generalizing known with
  | dock prev =>
    cases known with
    | nil => rfl
    | cons n r => exact False.elim (h.1 rfl)
  | @tip prev here next rest nt can more ih =>
    cases known with
    | nil => exact False.elim (nt h)
    | cons k r =>
      change here ≠ 15 ∧ neighbors c prev here = [k] ∧ Forced c here k r at h
      rw [h.2.1] at can
      have same : next = k := by simpa using can
      subst next
      simp [ih h.2.2]

theorem flipped (b : Band) (d x : Int) (h : b.contains d x) :
    b.flip.contains d (-x) := by
  rcases h with ⟨lo,hi⟩
  unfold Band.flip Band.contains
  simp only [Int.neg_mul]
  omega

theorem pullContains (b : DiscBand) (d : Int) (p : Disc) (t : Pose)
    (h : b.contains d p) :
    (transported t b).contains d ⟨pull t p.xyz, p.radius⟩ := by
  refine ⟨h.1, fun i => ?_⟩
  cases hb : (t i).neg
  · simpa [transported, pull, pullBands, hb] using h.2 (t i).axis
  · simpa [transported, pull, pullBands, hb] using flipped _ _ _ (h.2 (t i).axis)

theorem diffInside (a b : Band) (d x y : Int)
    (hx : a.contains d x) (hy : b.contains d y) :
    (delta a b).contains d (x-y) := by
  rcases hx with ⟨lx,hx⟩
  rcases hy with ⟨ly,hy⟩
  unfold delta Band.contains
  simp only [Int.sub_mul]
  omega

theorem added (a b : DiscBand) (d : Int) (x y : Disc)
    (hx : a.contains d x) (hy : b.contains d y) :
    (reach a b).contains d (x.radius+y.radius) := by
  rcases hx.1 with ⟨lx,hx⟩
  rcases hy.1 with ⟨ly,hy⟩
  unfold reach Band.contains
  simp only [Int.add_mul]
  omega

theorem squareLower (g z : Int) (hg : 0 ≤ g) (h : g ≤ z ∨ g ≤ -z) :
    g*g ≤ z*z := by
  rcases h with h | h
  · exact Int.mul_self_le_mul_self hg h
  · simpa only [Int.neg_mul_neg] using Int.mul_self_le_mul_self hg h

theorem squareUpper (g z : Int) (low : -g ≤ z) (high : z ≤ g) :
    z*z ≤ g*g := by
  by_cases hz : 0 ≤ z
  · exact Int.mul_self_le_mul_self hz high
  · simpa only [Int.neg_mul_neg] using
      Int.mul_self_le_mul_self (show 0 ≤ -z by omega) (show -z ≤ g by omega)

theorem capAxis (b : Band) (d x : Int) (hd : 0 < d) (h : b.contains d x) :
    sq x ≤ sq (upperAbs b * d) := by
  have low : -b.lo ≤ upperAbs b := by
    unfold upperAbs
    omega
  have high : b.hi ≤ upperAbs b := by
    unfold upperAbs
    omega
  have hl := Int.mul_le_mul_of_nonneg_right low (Int.le_of_lt hd)
  have hh := Int.mul_le_mul_of_nonneg_right high (Int.le_of_lt hd)
  rcases h with ⟨l,r⟩
  rw [Int.neg_mul] at hl
  simpa only [sq] using
    squareUpper (upperAbs b*d) x (by omega) (by omega)

theorem gapAxis (b : Band) (d x : Int) (hd : 0 < d) (h : b.contains d x) :
    sq (lowerAbs b * d) ≤ sq x := by
  unfold lowerAbs
  have h0 : 0 ≤ max (max b.lo (-b.hi)) 0 := by omega
  have nonneg := Int.mul_nonneg h0 (Int.le_of_lt hd)
  rcases h with ⟨l,r⟩
  simpa only [sq] using
    squareLower (max (max b.lo (-b.hi)) 0 * d) x nonneg (by
      by_cases a : max (max b.lo (-b.hi)) 0 = 0
      · rw [a, Int.zero_mul]
        omega
      · by_cases k : b.lo ≥ -b.hi
        · have z : max (max b.lo (-b.hi)) 0 = b.lo := by omega
          rw [z]
          exact Or.inl l
        · have z : max (max b.lo (-b.hi)) 0 = -b.hi := by omega
          rw [z,Int.neg_mul]
          omega)

theorem overlapInside (a b : DiscBand) (x y : Disc) (d : Int) (hd : 0 < d)
    (ha : a.contains d x) (hb : b.contains d y) (near : Near a b) :
    overlaps x y := by
  have lim0 := capAxis _ _ _ hd (diffInside _ _ _ _ _ (ha.2 0) (hb.2 0))
  have lim1 := capAxis _ _ _ hd (diffInside _ _ _ _ _ (ha.2 1) (hb.2 1))
  have lim2 := capAxis _ _ _ hd (diffInside _ _ _ _ _ (ha.2 2) (hb.2 2))
  have total := Int.add_le_add (Int.add_le_add lim0 lim1) lim2
  have r := (added a b d x y ha hb).1
  have nf := Int.mul_nonneg near.1 (Int.le_of_lt hd)
  have rs := Int.mul_self_le_mul_self nf r
  have sc := Int.mul_le_mul_of_nonneg_right near.2 (Int.mul_nonneg (Int.le_of_lt hd) (Int.le_of_lt hd))
  unfold overlaps
  unfold upperSq at sc
  simp only [sq, Int.mul_add, Int.add_mul, Int.mul_assoc,
    Int.mul_left_comm, Int.mul_comm] at total sc rs ⊢
  omega

theorem overlapsExcluded (a b : DiscBand) (x y : Disc) (d : Int) (hd : 0 < d)
    (ha : a.contains d x) (hb : b.contains d y) (far : Far a b)
    : ¬ overlaps x y := by
  have lim0 := gapAxis _ _ _ hd (diffInside _ _ _ _ _ (ha.2 0) (hb.2 0))
  have lim1 := gapAxis _ _ _ hd (diffInside _ _ _ _ _ (ha.2 1) (hb.2 1))
  have lim2 := gapAxis _ _ _ hd (diffInside _ _ _ _ _ (ha.2 2) (hb.2 2))
  have total := Int.add_le_add (Int.add_le_add lim0 lim1) lim2
  have hrad := added a b d x y ha hb
  have radiusPositive := Int.le_trans (Int.mul_nonneg far.1 (Int.le_of_lt hd)) hrad.1
  have rs := Int.mul_self_le_mul_self radiusPositive hrad.2
  have sc := Int.mul_lt_mul_of_pos_right far.2 (Int.mul_pos hd hd)
  intro h
  unfold overlaps at h
  unfold lowerSq at sc
  simp only [sq, Int.mul_add, Int.add_mul, Int.mul_assoc,
    Int.mul_left_comm, Int.mul_comm] at total sc rs h
  omega

def NearPad (a : DiscBand) : Option DiscBand → Prop
  | none => False
  | some b => Near a b

def FarPad (a : DiscBand) : Option DiscBand → Prop
  | none => True
  | some b => Far a b

instance (a : DiscBand) (b : Option DiscBand) : Decidable (NearPad a b) :=
  match b with
  | none => inferInstanceAs (Decidable False)
  | some box => inferInstanceAs (Decidable (Near a box))

instance (a : DiscBand) (b : Option DiscBand) : Decidable (FarPad a b) :=
  match b with
  | none => inferInstanceAs (Decidable True)
  | some box => inferInstanceAs (Decidable (Far a box))

theorem nearPadHits (a : DiscBand) (b : Option DiscBand)
    (x : Disc) (y : Option Disc) (d : Int) (hd : 0 < d)
    (ha : a.contains d x) (hb : diskMatch b y d) (c : NearPad a b) :
    recordedContact x y := by
  cases b with
  | none => exact False.elim c
  | some box =>
    cases y with
    | none => exact False.elim hb
    | some disk => exact overlapInside a box x disk d hd ha hb c

theorem farPadMisses (a : DiscBand) (b : Option DiscBand)
    (x : Disc) (y : Option Disc) (d : Int) (hd : 0 < d)
    (ha : a.contains d x) (hb : diskMatch b y d) (c : FarPad a b) :
    ¬ recordedContact x y := by
  cases b with
  | none =>
    cases y with
    | none => exact id
    | some _ => exact False.elim hb
  | some box =>
    cases y with
    | none => exact id
    | some disk => exact overlapsExcluded a box x disk d hd ha hb c

theorem onePad (tip : Disc) (pads : Fin 3 → Option Disc) (k : Fin 3)
    (h : recordedContact tip (pads k)) : contactsOneOf tip pads := by
  have v : k.val = 0 ∨ k.val = 1 ∨ k.val = 2 := by omega
  rcases v with h0 | h1 | h2
  · have eq : k = 0 := Fin.ext h0
    exact Or.inl (eq ▸ h)
  · have eq : k = 1 := Fin.ext h1
    exact Or.inr (Or.inl (eq ▸ h))
  · have eq : k = 2 := Fin.ext h2
    exact Or.inr (Or.inr (eq ▸ h))

theorem noPads (tip : Disc) (pads : Fin 3 → Option Disc)
    (a : ¬ recordedContact tip (pads 0)) (b : ¬ recordedContact tip (pads 1))
    (c : ¬ recordedContact tip (pads 2)) : ¬ contactsOneOf tip pads := by
  intro h
  rcases h with h | h | h
  · exact a h
  · exact b h
  · exact c h

end ContactDie
