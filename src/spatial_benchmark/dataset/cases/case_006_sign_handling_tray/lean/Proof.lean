import Spec

namespace SignTray

open SpatialProofs (Interval)

theorem recoverCenter {w : World} {e : Evidence} (h : Admissible e w)
    (calibration : CenterBand e) : e.center.Contains w.center.x := by
  have first := h.first
  have second := h.second
  unfold Interval.Contains lineOne at first
  unfold Interval.Contains lineTwo at second
  unfold CenterBand at calibration
  unfold Interval.Contains
  omega

theorem recoverTurn {w : World} {e : Evidence} (h : Admissible e w)
    (pose : PoseBand e) : w.halfTurn = true := by
  have clip := h.clip
  have diamond := h.diamond
  have crossed := h.crossed
  unfold Interval.Contains at clip diamond
  unfold PoseBand at pose
  cases direction : w.halfTurn
  · simp only [TurnMarks, direction, Bool.false_eq_true, ↓reduceIte] at crossed
    omega
  · rfl

theorem recoverProjection {w : World} {e : Evidence} (h : Admissible e w)
    (calibration : CenterBand e) (pose : PoseBand e) : (projection e).Contains (trayX w) := by
  have center := recoverCenter h calibration
  have turn := recoverTurn h pose
  have origin := h.origin
  have error := h.drift
  unfold Interval.Contains at center origin error
  simp only [Interval.Contains, trayX, turn, ↓reduceIte, projection]
  omega

theorem sourceInside {w : World} {e : Evidence} (admitted : Admissible e w)
    (center : CenterBand e) (pose : PoseBand e) (p : Choice)
    (inside : Inside e p) : Between w p := by
  have x := recoverProjection admitted center pose
  have a := admitted.rails p.pair.1
  have b := admitted.rails p.pair.2
  unfold Interval.Contains at x a b
  unfold Inside at inside
  cases p <;> simp only [Between, Choice.pair] at * <;> omega

theorem sourceOutside {w : World} {e : Evidence} (admitted : Admissible e w)
    (center : CenterBand e) (pose : PoseBand e) (p : Choice)
    (outside : Outside e p) : ¬ Between w p := by
  have x := recoverProjection admitted center pose
  have a := admitted.rails p.pair.1
  have b := admitted.rails p.pair.2
  unfold Interval.Contains at x a b
  unfold Outside at outside
  cases p <;> simp only [Between, Choice.pair] at * <;> omega

end SignTray
