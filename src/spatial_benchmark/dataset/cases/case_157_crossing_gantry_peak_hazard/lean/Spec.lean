import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["start", "peak", "end", "roof", "turn", "stop", "aA", "bA", "aB", "bB", "aC", "bC", "aD", "bD", "pA", "qA", "pB", "qB", "pC", "qC", "pD", "qD"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let a := option "a" c
  let b := option "b" c
  let p := option "p" c
  let q := option "q" c
  let turn := value "turn"
  let stop := value "stop"
  let t0 := max a p
  let t1 := min b q
  let h0 := value "start"
  let hp := value "peak"
  let h1 := value "end"
  let height := fun t => if t≤turn then
      (h0*turn+(hp-h0)*t)*(stop-turn)
    else (hp*(stop-turn)+(h1-hp)*(t-turn))*turn
  let ceiling := value "roof"*turn*(stop-turn)
  decide (0<a ∧ a<b ∧ b<stop ∧ 0<p ∧ p<q ∧ q<stop ∧
     (t1<t0 ∨ (height t0 < ceiling ∧ height t1 < ceiling ∧
       (turn ≤ t0 ∨ t1 ≤ turn ∨ height turn < ceiling))))

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
