import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

abbrev Edge := Nat × Nat

def oriented (sense : Int) (edge : Edge) : List Edge :=
  (if sense != 0 then [edge] else []) ++ (if sense != 1 then [(edge.2,edge.1)] else [])

def fitting (selected sense : Int) (lo hi : Edge) : List Edge :=
  (if selected != 1 then oriented sense lo else []) ++
  (if selected != 0 then oriented sense hi else [])

-- 0=S, 1=T, 2=H, 3=K, 4=A, 5=B, 6=C, 7=D.
def edges (values : List Int) : List Edge :=
  [(0,4),(2,6),(1,5),(3,7)] ++
  oriented values[0]! (0,2) ++ oriented values[1]! (1,3) ++
  fitting values[2]! values[4]! (3,2) (3,0) ++
  fitting values[3]! values[5]! (2,5) (2,7)

def reach (paths : List Edge) : Nat → List Nat → List Nat
  | 0, known => known
  | fuel+1, known =>
    let added := paths.filterMap fun (u,v) => if known.contains u then some v else none
    reach paths fuel (known ++ added).eraseDups

def verdicts (read : List Int) : List Int :=
  let a := reach (edges read) 7 [0]
  let b := reach (edges read) 7 [1]
  (List.range 4).map fun i => if a.contains (i+4) && b.contains (i+4) then 1 else 0

end Survey
