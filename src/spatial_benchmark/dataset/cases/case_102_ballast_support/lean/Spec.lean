import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def mass (read : List Int) (i : Nat) : Int :=
  let k := i * 4
  (read[k+1]! - read[k]!) * (read[k+3]! - read[k+2]!) * read[12+i]!

def centerNumerator (read : List Int) (sample axis : Nat) : Int :=
  let k := 2*axis
  mass read 0 * (read[k]! + read[k+1]!) +
  mass read 1 * (read[4+k]! + read[5+k]!) +
  2 * mass read 2 * read[31 + 2*sample + axis]!

def containsPoint (read : List Int) (option sample : Nat) : Bool :=
  let den := 2 * (mass read 0 + mass read 1 + mass read 2)
  let x := centerNumerator read sample 0
  let y := centerNumerator read sample 1
  let q := 15 + 4*option
  let a := read[q]! * den
  let b := read[q+1]! * den
  let c := read[q+2]! * den
  let d := read[q+3]! * den
  if option == 1 then decide (a ≤ x ∧ c ≤ y ∧ x+y ≤ b+c)
  else decide (a ≤ x ∧ x ≤ b ∧ c ≤ y ∧ y ≤ d)

def verdicts (read : List Int) : List Int :=
  (List.range 4).map fun option =>
    if (List.range 4).all (containsPoint read option) then 1 else 0

end Survey
