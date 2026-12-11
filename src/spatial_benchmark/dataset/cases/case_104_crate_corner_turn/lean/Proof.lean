import Spec

namespace Survey

theorem source_eq {observed candidate : List Int} (h : SourceAdmits observed candidate) :
    candidate = observed := h

theorem middle_pose_changes_station_b :
    let s := [6, -1, 5, -2, -28, -26, -17, -14, 1, 0, 3, 1, 2]
    let (u, v) := supportCorner s 1
    let gap := -s[5]!
    4*u < gap ∧ 4*v < gap ∧ safe s 1 = 0 := by decide

end Survey
