import Spec

namespace ReadingRoom

theorem sumBound (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (sum a b) (x + y) := by
  change a.lo + b.lo ≤ x + y ∧ x + y ≤ a.hi + b.hi
  rcases hx with ⟨_, _⟩
  rcases hy with ⟨_, _⟩
  constructor <;> omega

theorem subBound (a b : Band) (x y : Int) (hx : In a x) (hy : In b y) :
    In (sub a b) (x - y) := by
  change a.lo - b.hi ≤ x - y ∧ x - y ≤ a.hi - b.lo
  rcases hx with ⟨_, _⟩
  rcases hy with ⟨_, _⟩
  constructor <;> omega

theorem transported (e : Seen) (w : World) (h : admits e w) :
    contains (targetBox e) (target w) := by
  rcases h with ⟨_, hTurn, hLocal, hCenter, _⟩
  simp only [targetBox, target, hTurn]
  cases e.turned
  · exact ⟨sumBound _ _ _ _ hCenter.1 hLocal.1, sumBound _ _ _ _ hCenter.2 hLocal.2⟩
  · exact ⟨subBound _ _ _ _ hCenter.1 hLocal.1, subBound _ _ _ _ hCenter.2 hLocal.2⟩

theorem enclosed (e : Seen) (w : World) (h : admits e w) (k : Pick)
    (margin : definiteInside (targetBox e) (e.panel k)) :
    inside (target w) (w.panel k) := by
  rcases transported e w h with ⟨⟨_, _⟩, ⟨_, _⟩⟩
  have edges := h.2.2.2.2 k
  rcases edges with ⟨⟨_, _⟩, ⟨_, _⟩, ⟨_, _⟩, ⟨_, _⟩⟩
  rcases margin with ⟨_, _, _, _⟩
  exact ⟨by omega, by omega, by omega, by omega⟩

theorem excluded (e : Seen) (w : World) (h : admits e w) (k : Pick)
    (gap : definiteOutside (targetBox e) (e.panel k)) :
    ¬ inside (target w) (w.panel k) := by
  rcases transported e w h with ⟨⟨_, _⟩, ⟨_, _⟩⟩
  have edges := h.2.2.2.2 k
  rcases edges with ⟨⟨_, _⟩, ⟨_, _⟩, ⟨_, _⟩, ⟨_, _⟩⟩
  intro alleged
  rcases alleged with ⟨_, _, _, _⟩
  rcases gap with _ | _ | _ | _ <;> omega

end ReadingRoom
