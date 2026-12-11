import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["take", "back", "aA", "bA", "aB", "bB", "aC", "bC", "aD", "bD", "stop", "lugA", "lugB", "lugC", "lugD"]

def allowed (s : List Int) (c : String) : Bool :=
  let value := fun key : String => s[fields.idxOf key]!
  let option := fun key letter : String => value (key ++ letter)
  let take := value "take"
  let before := max 0 (option "a" c-take)
  let after := before + max 0 (option "b" c-min (value "back") take)
  let lug := option "lug" c
  decide (before<lug ∧ lug≤after ∧ lug<value "stop")

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if allowed s c then 1 else 0)

def stopOnly (s : List Int) : List Int :=
  let value := fun key : String => s[fields.idxOf key]!
  ["A", "B", "C", "D"].map fun c =>
    let held := max 0 (value ("a" ++ c) - value "take")
    let lug := value ("lug" ++ c)
    if held < lug ∧ lug < value "stop" then 1 else 0

end Survey
