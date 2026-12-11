import SpatialProofs

namespace Survey

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def blocked (s : List Int) (lamp : Nat) (x y : Int) : Bool :=
  let lx := s[lamp]!
  let ly := s[lamp + 1]!
  let heightDen := s[6]! - s[4]!
  let heightNum := (s[6]! - s[0]!) * s[5]!
  let den := x - lx
  let along := s[7]! - lx
  let yNum := ly * den + (y - ly) * along
  let zNum := heightNum * (den - along)
  decide
    (0 < along ∧ along < den ∧ 0 < heightDen ∧ 0 < zNum ∧
     zNum < s[8]! * heightDen * den ∧
     s[9]! * den < yNum ∧ yNum < s[10]! * den)

def verdicts (s : List Int) : List Int :=
  [11, 15, 19, 23].map fun i =>
    let inside :=
      [0, 2].all fun lamp =>
        [s[i]!, s[i + 1]!].all fun x =>
          [s[i + 2]!, s[i + 3]!].all fun y => blocked s lamp x y
    if inside then 1 else 0

end Survey
