import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def enabled (s : List Int) (pairs : List (Int × Int)) : List (Int × Int) :=
  (pairs.zip s).filterMap (fun (e,n) => if n = 1 then some e else none)

def visit (edges : List (Int × Int)) (visited : List Int) : List Int :=
  ((List.range 8).map Int.ofNat).filter (fun u =>
    visited.contains u || edges.any (fun e => e.2 == u && visited.contains e.1))

def walk (edges : List (Int × Int)) (n : Int) : List Int :=
  (List.range 8).foldl (fun seen _ => visit edges seen) [n]

def fittedEdges (s : List Int) (gate : Int) : List (Int × Int) :=
  let edges := enabled s [(0,1),(1,2),(0,4),(1,4),(6,3),(6,5),(7,6),(7,4)]
  edges ++ (if gate != 1 then [(6,1)] else []) ++ (if gate != 0 then [(1,6)] else [])

def bayVisits (s : List Int) (gate entry : Int) : List Int :=
  let seen := walk (fittedEdges s gate) entry
  [2,3,4,5].map (fun n => if seen.contains n then 1 else 0)

def verdictsWithGate (s : List Int) (gate : Int) : List Int :=
  let fitted := fittedEdges s gate
  let a := walk fitted 0
  let b := walk fitted 7
  [2,3,4,5].map (fun n => if a.contains n && b.contains n then 1 else 0)

def verdicts (s : List Int) : List Int := verdictsWithGate s s[8]!

end Survey
