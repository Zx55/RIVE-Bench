import Spec

namespace DiagonalPanels

theorem absStable {a b : Int} (lo : b-40 ≤ a) (hi : a ≤ b+40) :
    absI b-40 ≤ absI a ∧ absI a ≤ absI b+40 := by
  unfold absI
  by_cases ha : a < 0 <;> by_cases hb : b < 0 <;> simp only [ha, hb, if_true, if_false] <;> omega

theorem spanStable (orientation : Bool) {a b : Span} (h : agreeSpan a b) :
    transverse orientation b-40 ≤ transverse orientation a ∧
    transverse orientation a ≤ transverse orientation b+40 := by
  unfold agreeSpan near at h
  cases orientation
  · change absI (b.x+b.y)-40 ≤ absI (a.x+a.y) ∧ absI (a.x+a.y) ≤ absI (b.x+b.y)+40
    exact absStable (by omega) (by omega)
  · change absI (b.x-b.y)-40 ≤ absI (a.x-a.y) ∧ absI (a.x-a.y) ≤ absI (b.x-b.y)+40
    exact absStable (by omega) (by omega)

theorem preserveOrder (e : Evidence) (w : World) (choice rival : Mark)
    (h : Admits e w) (m : largerMarked e choice rival) :
    scaledWidth w rival < scaledWidth w choice := by
  have ⟨d, s, last⟩ := h
  have ⟨dpos, dsmall, dslarge⟩ := s
  have maxRival := spanStable e.northeast (last rival).1
  have minChoice := spanStable e.northeast (last choice).1
  have diamRival := (last rival).2.2
  have diamChoice := (last choice).2.1
  change w.diameter rival ≤ 156 at diamRival
  change 140 ≤ w.diameter choice at diamChoice
  unfold largerMarked at m
  have sharp :
      transverse e.northeast (w.panels rival)+33 ≤ transverse e.northeast (w.panels choice) := by
    omega
  have thick : w.diameter rival ≤ w.diameter choice+16 := by omega
  have probe := Int.mul_le_mul_of_nonneg_right sharp (show 0 ≤ w.scaleDen by omega)
  have limit := Int.mul_le_mul_of_nonneg_right thick (show 0 ≤ w.scaleNum by omega)
  simp only [Int.add_mul] at probe limit
  unfold scaledWidth
  rw [d]
  omega

theorem observedPair (e : Evidence) (w : World) (choice rival : Mark)
    (h : Admits e w) (m : goodPair e choice rival) : widerOrSame w choice rival := by
  cases m with
  | inl eq => exact .inl eq
  | inr more => exact .inr (preserveOrder e w choice rival h more)

theorem keptWinner (e : Evidence) (w : World) (choice : Mark) (h : Admits e w)
    (m : markedWidest e choice) : widest w choice :=
  ⟨observedPair e w choice .a h m.1,
    observedPair e w choice .b h m.2.1,
    observedPair e w choice .c h m.2.2.1,
    observedPair e w choice .d h m.2.2.2⟩

theorem singleComparison (w : World) (choice rival : Mark) (won : widest w choice) :
    widerOrSame w choice rival := by
  cases rival with
  | a => exact won.1
  | b => exact won.2.1
  | c => exact won.2.2.1
  | d => exact won.2.2.2

theorem rejected (e : Evidence) (w : World) (winner rival : Mark) (h : Admits e w)
    (notSame : rival ≠ winner) (m : largerMarked e winner rival) : ¬ widest w rival := by
  intro inconsistent
  have more := preserveOrder e w winner rival h m
  have other := singleComparison w rival winner inconsistent
  cases other with
  | inl same => exact notSame same
  | inr contradiction => omega

end DiagonalPanels
