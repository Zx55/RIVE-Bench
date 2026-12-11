import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["reach", "sense", "Aamber1a", "Aamber1r", "Aamber2a", "Aamber2r", "Ablue1a", "Ablue1r", "Ablue2a", "Ablue2r", "Bamber1a", "Bamber1r", "Bamber2a", "Bamber2r", "Bblue1a", "Bblue1r", "Bblue2a", "Bblue2r", "Camber1a", "Camber1r", "Camber2a", "Camber2r", "Cblue1a", "Cblue1r", "Cblue2a", "Cblue2r", "Damber1a", "Damber1r", "Damber2a", "Damber2r", "Dblue1a", "Dblue1r", "Dblue2a", "Dblue2r"]

def first (s : List Int) (c color : String) : Int :=
  let p := fun k => s[fields.idxOf k]!
  let candidates := ["1","2"].map (fun j =>
    let phase := p (c++color++j++"a")
    let radius := p (c++color++j++"r")
    if 0 < radius ∧ radius < p "reach" ∧ 0 < phase then (phase * p "sense") % 12 else 12)
  candidates.foldl min 12

def accepts (s : List Int) (c : String) : Bool :=
  decide (first s c "amber" < first s c "blue" ∧ first s c "blue" < 12)

def verdicts (s : List Int) : List Int :=
  ["B", "A", "C", "D"].map (fun c => if accepts s c then 1 else 0)

end Survey
