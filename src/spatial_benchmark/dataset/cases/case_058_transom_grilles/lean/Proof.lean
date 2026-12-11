import Spec

namespace Transom

def closedCheck (m reg : Cell → Bool) : Bool :=
  (List.finRange 25).all fun a =>
    !(reg a) || (List.finRange 25).all fun b =>
      !(adjacent a b && m b) || reg b

theorem everyCell (c : Cell) : c ∈ List.finRange 25 := by
  have h : c.val < (List.finRange 25).length := by simpa using c.isLt
  apply List.mem_of_getElem (i:=c.val) (h:=h)
  rw [List.getElem_finRange]
  apply Fin.ext
  rfl

theorem noEscape {m reg : Cell → Bool} {s t : Cell}
    (allowed : closedCheck m reg = true) (inside : reg s = true)
    (h : Reach m s t) : reg t = true := by
  induction h with
  | stay _ => exact inside
  | @next u b _ adj clear ih =>
    have a := List.all_eq_true.mp allowed u (everyCell u)
    simp only [ih, Bool.not_true, Bool.false_or] at a
    have one := List.all_eq_true.mp a b (everyCell b)
    simpa only [adj, clear, Bool.and_self, Bool.not_true, Bool.false_or] using one

theorem noReach {m reg : Cell → Bool} {s t : Cell}
    (allowed : closedCheck m reg = true) (inside : reg s = true)
    (outside : reg t = false) : ¬ Reach m s t := by
  intro path
  have p := noEscape allowed inside path
  rw [outside] at p
  cases p

def geometryCheck (e : Evidence) : Prop :=
  let s := e.size
  0 ≤ s.cutError.lo ∧ 0 ≤ s.seatError.lo ∧ 0 ≤ s.markedError.lo ∧
  s.cutError.hi+s.seatError.hi+s.markedError.hi < s.core.lo ∧
  s.cutError.hi+s.seatError.hi < s.link.lo ∧
  s.core.hi+s.cutError.hi+s.seatError.hi < 5000 ∧
  s.link.hi+s.cutError.hi+s.seatError.hi < 5000 ∧
  s.looseKey.hi < 0 ∧ (s.seatedKey.hi < 0 ∨ 0 < s.seatedKey.lo)

instance (e : Evidence) : Decidable (geometryCheck e) := by
  unfold geometryCheck
  infer_instance

theorem checkedGeometry {e : Evidence} {w : World}
    (h : Admits e w) (check : geometryCheck e) : stableGeometry w := by
  have p := h.2.1
  rcases h.2.2.1 with ⟨c,l,d,s,a,_,_⟩
  rcases check with ⟨dn,sn,an,ca,la,wa,wb,_,_⟩
  have dn' := Int.mul_nonneg dn (Int.le_of_lt p)
  have sn' := Int.mul_nonneg sn (Int.le_of_lt p)
  have an' := Int.mul_nonneg an (Int.le_of_lt p)
  have ca' := Int.mul_lt_mul_of_pos_right ca p
  have la' := Int.mul_lt_mul_of_pos_right la p
  have wa' := Int.mul_lt_mul_of_pos_right wa p
  have wb' := Int.mul_lt_mul_of_pos_right wb p
  unfold Band.fit at c l d s a
  simp only [Int.add_mul] at ca' la' wa' wb'
  unfold stableGeometry
  omega

theorem sideSign {s v : Int} {b : Band} (p : 0 < s) (h : b.fit s v)
    (q : b.hi < 0 ∨ 0 < b.lo) : decide (v < 0) = decide (b.hi < 0) := by
  rcases q with neg|pos
  · have sign := Int.lt_of_le_of_lt h.2 (Int.mul_neg_of_neg_of_pos neg p)
    simp [neg, sign]
  · have vpos := Int.lt_of_lt_of_le (Int.mul_pos pos p) h.1
    have lohi : b.lo ≤ b.hi := by
      by_cases z : b.lo ≤ b.hi
      · exact z
      · have zz : b.hi < b.lo := by omega
        have vv := Int.mul_lt_mul_of_pos_right zz p
        unfold Band.fit at h
        omega
    have bp : ¬ b.hi < 0 := by omega
    have vp : ¬ v < 0 := by omega
    simp [vp,bp]

theorem checkedPhase {e : Evidence} {w : World}
    (h : Admits e w) (check : geometryCheck e) : phase w = evidencePhase e := by
  rcases h.2.2.1 with ⟨_,_,_,_,_,loose,seated⟩
  rcases check with ⟨_,_,_,_,_,_,_,one,two⟩
  unfold phase evidencePhase
  rw [sideSign h.2.1 loose (Or.inl one), sideSign h.2.1 seated two]

theorem answerMatches {e : Evidence} {w : World} {k : Bay}
    (h : Admits e w) (g : geometryCheck e) :
    answer w k ↔ connects e.chart (evidencePhase e) e.slide k := by
  unfold answer
  rw [h.1,checkedPhase h g,h.2.2.2]

end Transom
