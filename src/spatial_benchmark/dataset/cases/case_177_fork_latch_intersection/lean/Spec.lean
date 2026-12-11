import SpatialProofs
import Std.Internal.Rat

namespace Survey

open Std.Internal

def SourceAdmits (observed candidate : List Int) : Prop := candidate = observed

def fields : List String := ["lane", "reach", "latchA", "latchB", "latchC", "latchD", "footA", "inA", "outA", "footB", "inB", "outB", "footC", "inC", "outC", "footD", "inD", "outD", "height"]

def accepts (s : List Int) (c : String) : Bool :=
  let p := fun k => s[fields.idxOf k]!
  let x := p ("foot"++c)+p "height"
  let delta := p "lane"-p ("latch"++c)
  decide (p ("in"++c) < x ∧ x < p ("out"++c) ∧ -p "reach" < delta ∧ delta < p "reach")

def verdicts (s : List Int) : List Int :=
  ["C", "B", "A", "D"].map (fun c => if accepts s c then 1 else 0)

end Survey
