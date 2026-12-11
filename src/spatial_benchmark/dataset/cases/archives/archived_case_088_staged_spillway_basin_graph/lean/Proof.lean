import Spec

namespace Survey

theorem source_eq {observed candidate : List Int}
    (h : SourceAdmits observed candidate) : candidate = observed := h

end Survey

namespace Survey

theorem ignoring_directions_adds_d :
    let edges := directedSills [8, 2, 7, 4, 9, 6, 8, 3, 3, 1, 1, 1, 15]
    basinVerdicts (wet (edges ++ edges.map (fun edge => (edge.2, edge.1)))) =
      [1, 1, 1, 1] := by decide

end Survey
