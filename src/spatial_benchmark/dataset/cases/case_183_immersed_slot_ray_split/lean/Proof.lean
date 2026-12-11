import Spec

namespace Survey

open Std.Internal

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

def sinSq (run drop : Rat) : Rat := run * run / (run * run + drop * drop)

theorem same_refractive_index :
    sinSq 3 4 / sinSq 5 12 = 1521 / 625 ∧
    sinSq 117 44 / sinSq 3 4 = 1521 / 625 := by decide

end Survey
