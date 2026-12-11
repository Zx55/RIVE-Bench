import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

theorem checking_only_stroke_ends_admits_A :
    endpointVerdicts [6,12,4,-1,1,2,5,6,8,1,10,-1,1,3,9,-8,8,1,-10,-6,1,-7,3,5,12,16,1] =
      [1,1,1,0] := by decide

end Survey
