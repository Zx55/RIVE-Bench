import Spec

namespace Survey

theorem source_eq {observed candidate : List Int} (h : SourceAdmits observed candidate) :
    candidate = observed := h

theorem checking_only_centers_admits_A_and_B :
    verdictsFor true [0,21,6,33,-3,3,18,24,2,13,31,37,5,10,28,45,-6,1,30,36,3,8,32,36,-6] =
      [1,1,0,1] := by decide

end Survey
