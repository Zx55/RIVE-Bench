import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["eye", "dDoor", "dGrille", "dTarget", "pA", "pB", "pC", "pD", "leftDoor", "rightDoor", "leftGrille", "rightGrille"]

def accepts (s : List Int) (c : String) : Bool :=
  let p := fun k => s[fields.idxOf k]!
  let door := p "eye" * p "dTarget" + p "dDoor" * (p ("p" ++ c) - p "eye")
  let grille := p "eye" * p "dTarget" + p "dGrille" * (p ("p" ++ c) - p "eye")
  decide (0 < p "dTarget" ∧
          p "leftDoor" * p "dTarget" < door ∧ door < p "rightDoor" * p "dTarget" ∧
          p "leftGrille" * p "dTarget" < grille ∧ grille < p "rightGrille" * p "dTarget")

def verdicts (s : List Int) : List Int :=
  ["A", "B", "C", "D"].map (fun c => if accepts s c then 1 else 0)

end Survey
