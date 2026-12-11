import Spec

namespace Stockroom

theorem fullRow (w : Shelf) :
    FitsRow w (leftWidth w / w.carton) (rightWidth w / w.carton) :=
  ⟨Nat.div_mul_le_self _ _, Nat.div_mul_le_self _ _⟩

theorem noLargerRow {w : Shelf} {a b : Nat} (pos : 0 < w.carton) (fit : FitsRow w a b) :
    a+b ≤ capacity w := by
  have l := (Nat.le_div_iff_mul_le pos).2 fit.1
  have r := (Nat.le_div_iff_mul_le pos).2 fit.2
  unfold capacity
  omega

theorem quotient {span carton n : Nat} (pos : 0 < carton)
    (place : n*carton ≤ span) (next : span < (n+1)*carton) : span/carton = n := by
  have l := (Nat.le_div_iff_mul_le pos).2 place
  have h := (Nat.div_lt_iff_lt_mul pos).2 next
  omega

theorem sideOfMount {w : Shelf} {live : Bool} (seen : Seen live w) :
    w.installedOffset = live := by
  rcases seen with ⟨chosen,off,mid,_,_,_,_,_⟩
  cases position : w.installedOffset <;> simp [liveSquare,position,off,mid] at chosen ⊢
  all_goals exact chosen

theorem offsetFive {w : Shelf} (seen : Seen true w) : capacity w = 5 := by
  have active := sideOfMount seen
  rcases seen with ⟨_,_,_,span,depth,off,_,width⟩
  have positive : 0 < w.carton := by omega
  have l : leftWidth w / w.carton = 2 := by
    apply quotient positive
    · simp [leftWidth,active]; omega
    · simp [leftWidth,active]; omega
  have r : rightWidth w / w.carton = 3 := by
    apply quotient positive
    · simp [rightWidth,leftWidth,active]; omega
    · simp [rightWidth,leftWidth,active]; omega
  simp [capacity,l,r]

theorem centerSix {w : Shelf} (seen : Seen false w) : capacity w = 6 := by
  have active := sideOfMount seen
  rcases seen with ⟨_,_,_,span,depth,_,mid,width⟩
  have positive : 0 < w.carton := by omega
  have l : leftWidth w / w.carton = 3 := by
    apply quotient positive
    · simp [leftWidth,active]; omega
    · simp [leftWidth,active]; omega
  have r : rightWidth w / w.carton = 3 := by
    apply quotient positive
    · simp [rightWidth,leftWidth,active]; omega
    · simp [rightWidth,leftWidth,active]; omega
  simp [capacity,l,r]

end Stockroom
