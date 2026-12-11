import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

def store : List Int := [2,1,3,6,4,8,-4,-1,2,6,-6,-2,2,8,-8,-5,13,14,4,5,-7,10]

theorem first_screen_alone_admits_B :
    verdictsFor 1 store = [1,1,0,0] := by decide

theorem second_screen_alone_admits_C :
    verdictsFor 2 store = [1,0,1,0] := by decide

theorem both_lit_endpoints_admit_D :
    verdictsFor 3 store = [1,0,0,1] := by decide

theorem filled_envelope_admits_C_and_D :
    verdictsFor 4 store = [1,0,1,1] := by decide

end Survey
