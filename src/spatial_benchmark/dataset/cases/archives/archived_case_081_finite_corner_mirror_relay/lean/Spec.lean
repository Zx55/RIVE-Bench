import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def viewValid (s : List Int) (i : Nat) : Bool :=
  let mx := s[0]!
  let my := s[1]!
  let x := s[i]!
  let y := s[i+1]!
  let tx := s[6]!
  let ty := s[7]!
  let dx := 2 * mx - tx - x
  let dy := 2 * my - ty - y
  let q := 4 * (y * dx + (mx - x) * dy)
  let r := 4 * ((2 * mx - x) * dy - (my - y) * dx)
  decide (x < mx ∧ tx < mx ∧ y < my ∧ ty < my ∧
    (mx - x) * dy < (my - y) * dx ∧
    s[2]! * dx < q ∧ q < s[3]! * dx ∧
    s[4]! * dy < r ∧ r < s[5]! * dy)

def verdicts (s : List Int) : List Int :=
  [8,10,12,14].map fun i => if viewValid s i then 1 else 0

end Survey
