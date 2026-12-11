import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def widen (seen : List Int) (edges : List (Int × Int)) : List Int :=
  seen ++ (((edges.filter fun e => seen.contains e.1).map Prod.snd).filter fun v => !seen.contains v)

def reach (edges : List (Int × Int)) : List Int :=
  ((List.range 6).foldl (fun seen _ => widen seen edges) [0])

def done (s : List Int) (closed : Int × Int) : Bool :=
  let gates := [(1,4), (1,2), (1,3), (3,5), (0,1)]
  let edges := if s[0]! == 1 then gates ++ [(2,3)] else gates
  let visited := reach (edges.filter fun edge => edge != closed)
  visited.contains 4 && !visited.contains 5

def verdicts (s : List Int) : List Int :=
  [(1,4), (1,2), (1,3), (3,5)].map fun e => if done s e then 1 else 0

end Survey
