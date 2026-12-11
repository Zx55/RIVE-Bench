import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

def exemplar : List Int := [12,12,6,2,-4,4,8,16,-12,9,-2,20,0,6,2,11,8,9]

theorem omitting_entry_admits_D :
    verdictsWith false true exemplar = [1,0,1,1] := by decide

theorem omitting_exit_admits_B :
    verdictsWith true false exemplar = [1,1,1,0] := by decide

end Survey
