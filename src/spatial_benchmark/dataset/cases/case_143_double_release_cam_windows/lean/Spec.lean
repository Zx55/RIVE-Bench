import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def separated (p stop lo hi left right : Int) : Bool :=
  (max left (max lo 0) < min (min right hi) (min stop p)) &&
  (max left (max (2*p-hi) p) < min (min right (2*p-lo)) stop) &&
  hi < p

def verdicts (s : List Int) : List Int :=
  (List.range 4).map (fun j =>
    let k := 2 + 4*j
    if separated s[0]! s[1]! s[k]! s[k+1]! s[k+2]! s[k+3]! then 1 else 0)

end Survey
