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

def inCycle (edges : List (Int × Int)) (x : Int) : Bool :=
  let neighbors := (edges.filter (fun e => e.1 = x)).map Prod.snd
  let without := edges.filter (fun e => e.1 != x && e.2 != x)
  neighbors.any (fun a => neighbors.any (fun b => a != b && (walk without a).contains b))

def verdicts (s : List Int) : List Int :=
  let e := enabled s [(0,1),(1,3),(2,6),(6,0),(3,4),(4,5),(5,3),(0,2)]
  let arcs := e ++ e.map Prod.swap
  [0,1,2,3].map (fun x => if inCycle arcs x then 1 else 0)

end Survey
