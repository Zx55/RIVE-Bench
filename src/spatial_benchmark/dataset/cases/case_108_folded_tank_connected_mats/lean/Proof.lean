import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

theorem checking_only_mat_corners_loses_A :
    cornerVerdicts [3,3,6,6,21,6,10,8,1,3,9,4,7,0,3,0,12,15,25,2,5,15,25,8,12] =
      [0,1,0,0] := by decide

end Survey
