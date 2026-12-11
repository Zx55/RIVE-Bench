import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def route (edges : List (Int × Int)) : Nat → Int → Int → Bool → Bool
  | 0, here, _, found => here == 0 && found
  | n + 1, here, mark, found =>
    (here == 0 && found) || edges.any (fun e =>
      if e.1 == here || e.2 == here then
        let there := if e.1 == here then e.2 else e.1
        route (edges.filter (· != e)) n there mark (found || there == mark)
      else false)

def verdicts (s : List Int) : List Int :=
  let common : List (Int × Int) := [(0,1),(1,2),(0,2),(2,3),(3,4),(2,4),(0,5),(5,6),(6,7),(5,7)]
  let stairs := if s[0]! == 1 then common ++ [(2,7)] else common
  ([6,7,1,3] : List Int).map fun mark => if route stairs (stairs.length) 0 mark false then 1 else 0

end Survey
