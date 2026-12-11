import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

theorem verticalSlideInside (left right lo hi point : Int)
    (h₁ : left < lo) (h₂ : hi < right) (h₃ : lo ≤ point) (h₄ : point ≤ hi) :
    point ≠ left ∧ point ≠ right := by omega

theorem verticalSlideOutside (left right lo point : Int)
    (h₁ : left < right) (h₂ : right < lo) (h₃ : lo ≤ point) :
    point ≠ left ∧ point ≠ right := by omega

theorem rejectedInteriorLoopVerticalSlide :
    ∀ point : Int, 3 ≤ point → point ≤ 4 → point ≠ 2 ∧ point ≠ 7 := by
  intro point low high
  exact verticalSlideInside 2 7 3 4 point (by decide) (by decide) low high

theorem rejectedExteriorLoopVerticalSlide :
    ∀ point : Int, 8 ≤ point → point ≤ 11 → point ≠ 2 ∧ point ≠ 7 := by
  intro point low _
  exact verticalSlideOutside 2 7 8 point (by decide) (by decide) low

end Survey
