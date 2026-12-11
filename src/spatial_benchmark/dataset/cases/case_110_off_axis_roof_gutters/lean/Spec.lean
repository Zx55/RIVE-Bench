import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

/-- Gradient components in a common scale for the 8 by 6 receiving awning. -/
def feedsTrough (s : List Int) (x y : Int) : Prop :=
  let dx := 6*(s[18]!-s[19]!)
  let dy := 8*(s[18]!-s[20]!)
  let target := if dy < 0 then 0 else 6
  let xdist := if dx < 0 then x else 8-x
  dy ≠ 0 ∧ s[17]! = target ∧ dx.natAbs * (target-y).natAbs < dy.natAbs * xdist.natAbs

instance (s : List Int) (x y : Int) : Decidable (feedsTrough s x y) := by
  unfold feedsTrough
  infer_instance

def verdicts (s : List Int) : List Int :=
  let a := s[0]!
  let b := s[1]!-a
  let value (i : Nat) :=
    let x := s[i]!
    let y := s[i+1]!
    let side := 8*(y-a)-b*x
    let north := 0 < side ∧ b*(6-y) < 8*x
    let east := side < 0 ∧ 8*(8-x) < b*y
    let south := side < 0 ∧ b*y < 8*(8-x)
    let gold := ((north ∧ s[12]! = 6) ∨ (south ∧ s[12]! = 0)) ∧ feedsTrough s s[13]! s[14]!
    let silver := ((east ∧ s[2]! = 8) ∨ (south ∧ s[2]! ≠ 8 ∧ s[3]! = 0)) ∧ feedsTrough s s[15]! s[16]!
    if gold ∨ silver then 1 else 0
  [value 4,value 6,value 8,value 10]

end Survey
