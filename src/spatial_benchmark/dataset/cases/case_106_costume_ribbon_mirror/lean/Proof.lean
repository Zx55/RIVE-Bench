import Spec

namespace Survey

theorem source_eq {observed candidate : List Int} (h : SourceAdmits observed candidate) :
    candidate = observed := h

theorem approach_alone_admits_D :
    verdictsWithReturn false [-6,8,7,11,-2,9,-14,-8,-2,4,3,10,-1,6,-2] = [0,0,1,1] := by decide

end Survey
