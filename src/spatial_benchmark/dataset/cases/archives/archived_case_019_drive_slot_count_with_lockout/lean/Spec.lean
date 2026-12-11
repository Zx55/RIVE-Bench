import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["v", "w", "stop", "pitch", "rA", "bA", "rB", "bB", "rC", "bC", "rD", "bD", "aA", "zA", "aB", "zB", "aC", "zC", "aD", "zD"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let red := option "r" c
  let blue := option "b" c
  let a := option "a" c
  let b := option "z" c
  let v := value "v"
  let w := value "w"
  let period := value "pitch"
  let stop := value "stop"
  let strikes := (List.range (Int.toNat (v*stop/period) + 1)).filter (fun k =>
    let r := red + period*Int.ofNat k
    let err := (r*w-blue*v) % (period*v)
    decide (r < v*stop ∧ a*v ≤ r ∧ r ≤ b*v ∧ v < min err (period*v-err)))
  decide (a<b ∧ 1≤red ∧ red<period ∧ 1≤blue ∧ blue<period ∧ strikes.length=2)

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

end Survey
