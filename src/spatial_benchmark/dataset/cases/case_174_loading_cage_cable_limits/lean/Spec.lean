import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["cap","lead","yA","xA","tailA","xB","yC","xC","yD","xD","riseC","cageXlo","cageXhi","cageYlo","cageYhi"]

def accepts (s : List Int) (c : String) : Bool :=
  let p := fun k => s[fields.idxOf k]!
  let len := if c="A" then -p "yA"+p "xA"+p "tailA" else
    if c="B" then p "xB" else if c="C" then p "yC"+p "xC"+p "riseC"
    else p "yD"+p "xD"
  let y := p ("y"++c)
  let obstr := decide (p "cageXlo" ≤ p ("x"++c) ∧ 0 ≤ p "cageXhi" ∧
     p "cageYlo" ≤ y ∧ y ≤ p "cageYhi")
  decide (p "lead"+len≤p "cap") && !(if c="B" then decide (
      p "cageXlo" ≤ p "xB" ∧ 0 ≤ p "cageXhi" ∧ p "cageYlo" ≤ 0 ∧ 0 ≤ p "cageYhi") else obstr)

def verdicts (s : List Int) : List Int :=
  ["B", "A", "C", "D"].map (fun c => if accepts s c then 1 else 0)

end Survey
