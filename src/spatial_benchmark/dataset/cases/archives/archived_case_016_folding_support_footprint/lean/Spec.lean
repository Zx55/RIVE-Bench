import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

abbrev P := Int × Int

def cross (a b c : P) : Int :=
  (b.1-a.1)*(c.2-a.2) - (b.2-a.2)*(c.1-a.1)

def inside (points : List P) (p : P) : Bool :=
  (points.zip (points.drop 1 ++ points.take 1)).all fun (a,b) => decide (0 < cross a b p)

def verdicts (r : List Int) : List Int :=
  let f0 := (r[0]!+r[2]!,r[3]!)
  let f1 := (r[1]!-r[4]!,r[5]!)
  let f2 := (r[1]!-r[6]!,r[7]!)
  let f3 := (r[0]!+r[8]!,r[9]!)
  let points := [f0,f1,f2,f3] ++ if r[10]! = 0 then [(r[11]!,r[12]!)] else []
  (List.range 4).map fun i => if inside points (r[13+2*i]!, r[14+2*i]!) then 1 else 0

end Survey
