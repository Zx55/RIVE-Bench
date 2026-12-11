import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

theorem contactUnderRadiusBound (r : Int) (hrs : 0 < r) :
    ¬ r < 4 * (0 : Int) := by omega

theorem clearanceUnderRadiusBound (r gap : Int) (bound : r ≤ 9)
    (clearance : 9 < 4 * gap) : r < 4 * gap := by omega

end Survey
