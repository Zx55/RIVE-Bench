import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["shift","leftOffset","rightOffset","arm","frameLo","frameHi","pA","pB","pC","pD","radius"]

def value (s : List Int) (k : String) : Int := s[fields.idxOf k]!

def accepts (s : List Int) (c : String) : Bool :=
  let p := value s
  let l := p ("p"++c) - p "radius"
  let h := p ("p"++c) + p "radius"
  let loEdge := p "leftOffset" + p "shift" - p "arm"
  let hiEdge := p "rightOffset" + p "shift" + p "arm"
  decide (p "frameLo" < l ∧ h < p "frameHi" ∧
          (h < loEdge ∨ hiEdge < l ∨ hiEdge < loEdge))

abbrev phaseCovers (s : List Int) (c : String) (x y d : Int) : Prop :=
  let p := value s
  let l := p ("p"++c) - p "radius"
  let h := p ("p"++c) + p "radius"
  let lo := d*(p "leftOffset" + p "shift")-p "arm"*x
  let hi := d*(p "rightOffset" + p "shift")+p "arm"*y
  p "frameLo" < l ∧ h < p "frameHi" ∧ (d*h < lo ∨ hi < d*l ∨ hi < lo)

def verdicts (s : List Int) : List Int :=
  ["A", "B", "D", "C"].map (fun c => if accepts s c then 1 else 0)

end Survey
