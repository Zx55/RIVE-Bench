import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def inheritReachability (edges : List (Int × Int)) (visited : List Int) : List Int :=
  ((List.range 7).map Int.ofNat).filter (fun target =>
    visited.contains target ||
      edges.any (fun edge => edge.2 == target && visited.contains edge.1))

def directedSills (s : List Int) : List (Int × Int) :=
  let fixed : List (Int × Int) := [(0,2), (0,1), (1,3), (1,4), (1,6), (2,5), (4,6), (2,4)]
  let feed := if s[10]! = 1 then (1,2) else (2,1)
  let check := if s[11]! = 1 then (6,1) else (1,6)
  ((fixed ++ [feed, check]).zip s).filterMap
    (fun (edge, crest) => if 2 * crest < s[12]! then some edge else none)

def wet (edges : List (Int × Int)) : List Int :=
  (List.range 6).foldl (fun visited _ => inheritReachability edges visited) [0]

def basinVerdicts (visited : List Int) : List Int :=
  [3,4,5,6].map (fun basin => if visited.contains basin then 1 else 0)

def verdicts (s : List Int) : List Int :=
  basinVerdicts (wet (directedSills s))

end Survey
