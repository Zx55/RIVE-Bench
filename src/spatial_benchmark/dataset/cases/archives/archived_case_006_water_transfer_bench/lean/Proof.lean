import Spec

namespace WaterTransfer

open SpatialProofs (Interval)

theorem balance_gives_equal_surfaces {w : World} (balance : Balanced w) :
    w.receiver = Supply w := by
  unfold Balanced at balance
  omega

theorem transfer {e : Evidence} {w : World} (h : Admissible e w) :
    (ObservedSupply e).Contains w.receiver := by
  have equal := balance_gives_equal_surfaces h.resting.1
  have route := h.active
  have triangle := h.triangle
  have ring := h.ring
  rw [equal]
  cases branch : e.feed <;> simp_all [ObservedSupply, Supply]

theorem certifiesWet {e : Evidence} {w : World} (h : Admissible e w)
    {p : Outlet} (enough : GuaranteedWet e p) : Wet w p := by
  have water := transfer h
  have center := h.seen p
  have rim := h.radius
  unfold Interval.Contains at water center rim
  unfold GuaranteedWet at enough
  unfold Wet
  omega

theorem certifiesUnwet {e : Evidence} {w : World} (h : Admissible e w)
    {p : Outlet} (above : GuaranteedUnwet e p) : ¬ Wet w p := by
  have water := transfer h
  have center := h.seen p
  have rim := h.radius
  unfold Interval.Contains at water center rim
  unfold GuaranteedUnwet at above
  unfold Wet
  omega

theorem certifiesRival {e : Evidence} {w : World} (h : Admissible e w)
    {p other : Outlet} (enough : SourceWinsAgainst e p other) : WinsAgainst w p other := by
  rcases enough with same | above | higher
  · exact Or.inl same
  · exact Or.inr (Or.inl (certifiesUnwet h above))
  · have rival := h.seen other
    have chosen := h.seen p
    unfold Interval.Contains at rival chosen
    exact Or.inr (Or.inr (by omega))

theorem certifiesWinner {e : Evidence} {w : World} (h : Admissible e w)
    {p : Outlet} (win : SourceBest e p) : HighestWet w p := by
  exact ⟨certifiesWet h win.1, certifiesRival h win.2.1,
    certifiesRival h win.2.2.1, certifiesRival h win.2.2.2.1,
    certifiesRival h win.2.2.2.2⟩

theorem uniqueWinner {w : World} {p q : Outlet} (one : HighestWet w p)
    (two : HighestWet w q) : p = q := by
  have h1 : ∀ other : Outlet, WinsAgainst w p other := by
    intro other
    cases other
    · exact one.2.1
    · exact one.2.2.1
    · exact one.2.2.2.1
    · exact one.2.2.2.2
  have h2 : ∀ other : Outlet, WinsAgainst w q other := by
    intro other
    cases other
    · exact two.2.1
    · exact two.2.2.1
    · exact two.2.2.2.1
    · exact two.2.2.2.2
  rcases h1 q with same | dry | above
  · exact same
  · exact False.elim (dry two.1)
  · rcases h2 p with same | dry | above'
    · exact same.symm
    · exact False.elim (dry one.1)
    · omega

end WaterTransfer
